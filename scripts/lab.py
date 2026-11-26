#!/usr/bin/env python3
"""Restart an existing EdgeGallery lab without rebuilding or deleting its data."""
import argparse
import datetime
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
ORDER = [
    'mep-local', 'user-mgmt-local', 'applcm-local', 'apprulemgr-local',
    'inventory-local', 'apm-local', 'appo-local', 'appstore-local',
    'user-mgmt-fe-local', 'mepm-fe-local', 'appstore-fe-local', 'mec-hello-app',
]
STANDALONE = {'mep-agent-test'}
AUTH_KEY = 'user-mgmt-master/user-mgmt-local/.local/public.pem'


class LabError(Exception):
    pass


class Lab:
    def __init__(self, root, dry_run=False, skip_minikube=False, timeout=300):
        self.root = Path(root).resolve()
        self.state_file = self.root / 'scripts/.local/lab-state.json'
        self.dry_run, self.skip_minikube, self.timeout = dry_run, skip_minikube, timeout
        self.env = dict(os.environ)
        for key in ('COMPOSE_FILE', 'COMPOSE_PROJECT_NAME', 'COMPOSE_PROFILES', 'COMPOSE_ENV_FILES'):
            self.env.pop(key, None)
        self.retags = []
        self.docker = ['docker']
        config = self.root / 'mep-master/mep-local/.docker-cli'
        if (config / 'config.json').is_file():
            self.docker += ['--config', str(config)]

    def call(self, args, capture=False, mutate=False, check=True):
        if mutate:
            print(('[dry-run] ' if self.dry_run else '> ') + shlex.join(args), flush=True)
            if self.dry_run:
                return ''
        p = subprocess.run(args, cwd=self.root, env=self.env, text=True,
                           stdout=subprocess.PIPE if capture else None,
                           stderr=subprocess.PIPE if capture else None)
        if check and p.returncode:
            raise LabError(f'Lệnh lỗi ({p.returncode}): {shlex.join(args)}\n'
                           + ((p.stderr or '').strip() if capture else 'Xem lỗi phía trên.'))
        return p.stdout or ''

    def containers(self):
        ids = self.call(self.docker + ['ps', '-aq'], capture=True).split()
        return json.loads(self.call(self.docker + ['inspect', *ids], capture=True)) if ids else []

    def relative(self, path):
        p = Path(path).resolve()
        try:
            return str(p.relative_to(self.root))
        except ValueError:
            raise LabError(f'Compose nằm ngoài workspace: {p}; dừng để tránh tác động project khác.')

    def path(self, rel):
        p = (self.root / rel).resolve()
        self.relative(p)
        if not p.is_file():
            raise LabError(f'Thiếu file: {p}. Không tự tạo lại secret/config.')
        return p

    def discover(self, containers):
        projects, standalone, peers, volumes = {}, [], [], set()
        proxy_ip = ''
        for c in containers:
            name = c['Name'].lstrip('/')
            labels = c['Config'].get('Labels') or {}
            project = labels.get('com.docker.compose.project')
            if project in ORDER:
                files = labels.get('com.docker.compose.project.config_files', '').split(',')
                if not files or not files[0]:
                    raise LabError(f'{name}: thiếu nhãn Compose config_files.')
                files = [self.relative(f) for f in files]
                item = projects.setdefault(project, {'name': project, 'files': [], 'services': [], 'images': {}})
                for f in files:
                    if f not in item['files']:
                        item['files'].append(f)
                service = labels['com.docker.compose.service']
                if service not in item['services']:
                    item['services'].append(service)
                image_id = c.get('Image', '')
                if image_id:
                    if item['images'].get(service, image_id) != image_id:
                        raise LabError(f'{project}/{service}: nhiều replica dùng image khác nhau.')
                    item['images'][service] = image_id
                for mount in c.get('Mounts', []):
                    if mount['Type'] == 'volume':
                        volumes.add(mount['Name'])
                net = c['NetworkSettings']['Networks'].get('minikube')
                if net is not None:
                    peers.append({'name': name, 'project': project,
                                  'aliases': net.get('Aliases') or []})
                if name == 'inventory-local-mepm-proxy-1':
                    proxy_ip = c['NetworkSettings']['Networks'].get(
                        'inventory-local_inventory', {}).get('IPAddress', '')
            elif name in STANDALONE:
                standalone.append({'name': name, 'id': c['Id'],
                                   'running': c['State']['Running']})
        for item in projects.values():
            # Every container lists the base first, but overrides can differ by service.
            # Preserve ordering constraints from each original config_files list.
            constraints = []
            for c in containers:
                labels = c['Config'].get('Labels') or {}
                if labels.get('com.docker.compose.project') == item['name']:
                    fs = [self.relative(f) for f in labels['com.docker.compose.project.config_files'].split(',')]
                    constraints.extend(zip(fs, fs[1:]))
            pending, ordered = list(item['files']), []
            while pending:
                candidates = [f for f in pending if not any(b == f and a in pending for a, b in constraints)]
                if not candidates:
                    raise LabError(f"Thứ tự override mâu thuẫn: {item['name']}")
                ordered.append(candidates[0]); pending.remove(candidates[0])
            item['files'] = ordered
            item['services'].sort()
        profile = Path.home() / '.minikube/profiles/minikube/config.json'
        mini = None
        if profile.is_file():
            config = json.loads(profile.read_text())
            if config.get('Driver') != 'docker':
                raise LabError('Script này chỉ hỗ trợ profile minikube dùng Docker driver.')
            mini = {'profile': 'minikube', 'ip': (config.get('Nodes') or [{}])[0].get('IP', '')}
        if not projects:
            raise LabError('Không tìm thấy Compose EdgeGallery đã triển khai; không ghi đè snapshot cũ.')
        return {'version': 1, 'captured_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                'projects': [projects[p] for p in ORDER if p in projects],
                'standalone': standalone, 'minikube_peers': peers, 'minikube': mini,
                'volumes': sorted(volumes), 'mepm_proxy_ip': proxy_ip}

    def save(self, state):
        if self.dry_run:
            print('[dry-run] Không ghi snapshot.')
            return
        self.state_file.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        temp = self.state_file.with_suffix('.tmp')
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.write('\n')
        temp.replace(self.state_file)
        print(f'Đã lưu {self.state_file} (không lưu token/password).')

    def state(self):
        if self.state_file.is_file():
            state = json.loads(self.state_file.read_text())
            if state.get('version') != 1 or any(p['name'] not in ORDER for p in state['projects']):
                raise LabError('Snapshot không hợp lệ.')
            state['projects'].sort(key=lambda p: ORDER.index(p['name']))
            return state
        state = self.discover(self.containers())
        self.save(state)
        return state

    def compose(self, project):
        files = [self.path(f) for f in project['files']]
        base = files[0].parent
        args = self.docker + ['compose', '--project-name', project['name'], '--project-directory', str(base)]
        if (base / '.env').is_file():
            args += ['--env-file', str(base / '.env')]
        for f in files:
            args += ['-f', str(f)]
        return args

    def preflight(self, state, action):
        if any('auth.yaml' in f for p in state['projects'] for f in p['files']):
            self.env['JWT_PUBLIC_KEY'] = self.path(AUTH_KEY).read_text().strip()
            if not self.env['JWT_PUBLIC_KEY']:
                raise LabError('JWT public key rỗng.')
        images = {}
        self.retags = []
        for project in state['projects']:
            command = self.compose(project)
            cfg = json.loads(self.call(command + ['config', '--format', 'json'], capture=True))
            for service in project['services']:
                if service not in cfg['services']:
                    raise LabError(f"Service không còn trong Compose: {project['name']}/{service}")
                spec = cfg['services'][service]
                desired = spec.get('image') or f"{project['name']}-{service}"
                images.setdefault(desired, set()).add(project.get('images', {}).get(service, ''))
                if action == 'up':
                    for mount in spec.get('volumes', []):
                        if mount.get('type') == 'bind' and not Path(mount['source']).exists():
                            raise LabError(f"Thiếu bind mount: {mount['source']}")
            if action == 'up':
                for secret in cfg.get('secrets', {}).values():
                    if secret.get('file') and not Path(secret['file']).is_file():
                        raise LabError(f"Thiếu secret file: {secret['file']}")
        if action == 'up':
            if state['volumes']:
                self.call(self.docker + ['volume', 'inspect', *state['volumes']], capture=True)
            for tag, saved_ids in sorted(images.items()):
                found = json.loads(self.call(self.docker + ['image', 'inspect', tag],
                                            capture=True, check=False) or '[]')
                if found:
                    continue
                saved_ids.discard('')
                if len(saved_ids) != 1:
                    raise LabError(f'Thiếu image {tag}; không xác định được image cũ duy nhất để khôi phục tag.')
                image_id = next(iter(saved_ids))
                self.call(self.docker + ['image', 'inspect', image_id], capture=True)
                self.retags.append((image_id, tag))
                print(f'Image {tag} mất tag; sẽ khôi phục từ image ID đang có {image_id[:19]}.')
        if state.get('minikube') and not self.skip_minikube:
            if not (Path.home() / '.minikube/profiles/minikube/config.json').is_file():
                raise LabError('Profile minikube đã mất; không tự tạo cluster rỗng thay cluster cũ.')
            self.call(['minikube', 'version', '--short'], capture=True)
        print(f"Preflight OK: {len(state['projects'])} project; action={action}.")

    def managed_peer(self, peer, by_name):
        c = by_name.get(peer['name'])
        if c and (c['Config'].get('Labels') or {}).get('com.docker.compose.project') != peer['project']:
            raise LabError(f"Container {peer['name']} không còn thuộc project đã lưu.")
        return c

    def detach_peers(self, state):
        by_name = {c['Name'].lstrip('/'): c for c in self.containers()}
        for peer in state['minikube_peers']:
            c = self.managed_peer(peer, by_name)
            if not c or 'minikube' not in c['NetworkSettings']['Networks']:
                continue
            if c['State']['Running']:
                self.call(self.docker + ['stop', '--time', '30', peer['name']], mutate=True)
            self.call(self.docker + ['network', 'disconnect', 'minikube', peer['name']], mutate=True)

    def start_minikube(self, state):
        if not state.get('minikube') or self.skip_minikube:
            return
        containers = self.containers()
        node = next((c for c in containers if c['Name'] == '/minikube'), None)
        # On host reboot Docker may start Kong/plugin before Minikube and take its IP.
        if not node or not node['State']['Running']:
            self.detach_peers(state)
        self.call(['minikube', '-p', 'minikube', 'start'], mutate=True)
        # 'stop' kept containers but detached their Minikube network; restore aliases.
        by_name = {c['Name'].lstrip('/'): c for c in self.containers()}
        for peer in state['minikube_peers']:
            c = self.managed_peer(peer, by_name)
            if not c or 'minikube' in c['NetworkSettings']['Networks']:
                continue
            args = self.docker + ['network', 'connect']
            for alias in peer['aliases']:
                args += ['--alias', alias]
            self.call(args + ['minikube', peer['name']], mutate=True)
        if self.dry_run:
            print('[dry-run] Sau minikube start: nối lại network minikube cho peer còn tồn tại.')

    def lifecycle(self, state, action):
        self.preflight(state, action)
        if action == 'up':
            for image_id, tag in self.retags:
                self.call(self.docker + ['image', 'tag', image_id, tag], mutate=True)
            self.start_minikube(state)
            for project in state['projects']:
                self.call(self.compose(project) + ['up', '-d', '--no-build', '--pull', 'never',
                          '--wait', '--wait-timeout', str(self.timeout), *project['services']], mutate=True)
            by_name = {c['Name'].lstrip('/'): c for c in self.containers()}
            for old in state['standalone']:
                if not old['running']:
                    continue
                c = by_name.get(old['name'])
                if not c or c['Id'] != old['id']:
                    raise LabError(f"Standalone {old['name']} đã bị thay/xóa; không tự dựng lại credential.")
                self.call(self.docker + ['start', old['name']], mutate=True)
            if not self.dry_run:
                self.report_addresses(state)
        else:
            by_name = {c['Name'].lstrip('/'): c for c in self.containers()}
            for old in state['standalone']:
                if old['name'] in by_name:
                    self.call(self.docker + ['stop', '--time', '30', old['name']], mutate=True)
            for project in reversed(state['projects']):
                # No -v, --rmi, prune, or --remove-orphans.
                self.call(self.compose(project) + [action, '--timeout', '30'], mutate=True)
            if state.get('minikube') and not self.skip_minikube:
                if action == 'stop':
                    self.detach_peers(state)
                self.call(['minikube', '-p', 'minikube', 'stop'], mutate=True)
        print('Hoàn tất dry-run.' if self.dry_run else f'Hoàn tất {action}.')

    def report_addresses(self, state):
        for c in self.containers():
            if c['Name'] == '/inventory-local-mepm-proxy-1':
                ip = c['NetworkSettings']['Networks'].get('inventory-local_inventory', {}).get('IPAddress', '')
                print(f'MEPM proxy IP: {ip}; snapshot: {state.get("mepm_proxy_ip") or "chưa ghi nhận"}.')
                if state.get('mepm_proxy_ip') and ip != state['mepm_proxy_ip']:
                    print('IP proxy đã đổi: kiểm tra mepmIp trong Postman và bản ghi MEPM/host Inventory trước demo.')
        if state.get('minikube') and not self.skip_minikube:
            ip = self.call(['minikube', '-p', 'minikube', 'ip'], capture=True).strip()
            print(f'Minikube IP: {ip}; snapshot: {state["minikube"]["ip"]}.')
            if ip != state['minikube']['ip']:
                print('IP node đã đổi: kiểm tra hostIp, export kubeconfig và upload lại bằng L17 trước deploy.')
        print('Health container không thay thế kiểm thử API; xem scripts/README.md cho bước kiểm tra tiếp.')

    def status(self):
        for c in self.containers():
            project = (c['Config'].get('Labels') or {}).get('com.docker.compose.project', '')
            name = c['Name'].lstrip('/')
            if project in ORDER or name in STANDALONE or name == 'minikube':
                health = c['State'].get('Health', {}).get('Status', '')
                print(f'{name:45} {c["State"]["Status"]:12} {health}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['snapshot', 'stop', 'down', 'up', 'status'])
    parser.add_argument('--dry-run', action='store_true', help='Chỉ kiểm tra và in lệnh, không đổi runtime/snapshot')
    parser.add_argument('--skip-minikube', action='store_true', help='Tự quản lý Minikube; không stop/start/disconnect')
    parser.add_argument('--wait-timeout', type=int, default=300, help='Timeout giây mỗi Compose project khi up')
    args = parser.parse_args()
    if args.wait_timeout < 1:
        parser.error('--wait-timeout phải lớn hơn 0')
    lab = Lab(ROOT, args.dry_run, args.skip_minikube, args.wait_timeout)
    try:
        if args.action == 'status':
            lab.status()
        elif args.action == 'snapshot':
            state = lab.discover(lab.containers())
            lab.preflight(state, 'snapshot')
            lab.save(state)
            print('Projects: ' + ', '.join(p['name'] for p in state['projects']))
        else:
            lab.lifecycle(lab.state(), args.action)
    except (LabError, OSError, ValueError, KeyError) as e:
        print(f'LỖI: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
