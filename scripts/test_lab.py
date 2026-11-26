#!/usr/bin/env python3
"""Offline regression checks: never invokes Docker or Minikube."""
import copy
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('lab', Path(__file__).with_name('lab.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def container(root, name, project='', files=None, running=True, networks=None):
    labels = {}
    if project:
        labels = {'com.docker.compose.project': project,
                  'com.docker.compose.service': name.split('-')[-1],
                  'com.docker.compose.project.config_files': ','.join(str(root / f) for f in files)}
    return {'Name': '/' + name, 'Id': name + '-id', 'Config': {'Labels': labels},
            'State': {'Running': running, 'Status': 'running' if running else 'exited'},
            'NetworkSettings': {'Networks': networks or {}}, 'Mounts': []}


class FakeLab(mod.Lab):
    def __init__(self, root, containers):
        super().__init__(root)
        self.current = copy.deepcopy(containers)
        self.calls = []
        self.fail_on = None

    def containers(self):
        return self.current

    def preflight(self, state, action):
        pass

    def compose(self, project):
        return ['docker', 'compose', '-p', project['name']]

    def call(self, args, capture=False, mutate=False, check=True):
        self.calls.append(list(args))
        if self.fail_on and self.fail_on in args:
            raise mod.LabError('Injected failure')
        if args[:3] == ['docker', 'network', 'disconnect']:
            for c in self.current:
                if c['Name'] == '/' + args[-1]:
                    c['NetworkSettings']['Networks'].pop('minikube', None)
        return ''

    def report_addresses(self, state):
        pass


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.home = patch.object(Path, 'home', return_value=self.root)
        self.home.start()
        self.addCleanup(self.home.stop)
        self.lab = mod.Lab(self.root)

    def state(self):
        return {'projects': [{'name': p, 'services': ['web'], 'files': ['compose.yaml']}
                             for p in ['mep-local', 'applcm-local', 'inventory-local']],
                'standalone': [], 'minikube': {'profile': 'minikube'},
                'minikube_peers': [], 'volumes': []}

    def test_discover_only_lab_and_merge_overrides(self):
        c = [container(self.root, 'app-plugin', 'applcm-local',
                       ['a/compose.yaml', 'k/k8s.yaml', 'auth/auth.yaml']),
             container(self.root, 'mep-web', 'mep-local', ['m/compose.yaml']),
             container(self.root, 'app-db', 'applcm-local', ['a/compose.yaml']),
             container(self.root, 'dbt-db', 'dbt_airflow_project', ['foreign.yaml']),
             container(self.root, 'mep-agent-test', running=False)]
        state = self.lab.discover(c)
        self.assertEqual([p['name'] for p in state['projects']], ['mep-local', 'applcm-local'])
        self.assertEqual(state['projects'][1]['files'], ['a/compose.yaml', 'k/k8s.yaml', 'auth/auth.yaml'])
        self.assertFalse(state['standalone'][0]['running'])
        self.assertNotIn('Config', str(state))

    def test_reject_compose_outside_workspace(self):
        with self.assertRaises(mod.LabError):
            self.lab.discover([container(self.root, 'mep-db', 'mep-local', ['/outside/compose.yaml'])])

    def test_empty_discovery_does_not_replace_snapshot(self):
        self.lab.save({'version': 1, 'projects': []})
        before = self.lab.state_file.read_text()
        with self.assertRaises(mod.LabError):
            self.lab.discover([])
        self.assertEqual(before, self.lab.state_file.read_text())

    def test_dry_run_never_executes_mutation(self):
        self.lab.dry_run = True
        with patch.object(mod.subprocess, 'run', side_effect=AssertionError('must not execute')):
            self.lab.call(['docker', 'compose', 'down'], mutate=True)
        self.lab.save({})
        self.assertFalse(self.lab.state_file.exists())

    def test_missing_tag_is_planned_without_mutating_preflight(self):
        (self.root / 'compose.yaml').write_text('services: {}')
        state = self.state()
        state['projects'] = [{'name': 'mep-local', 'files': ['compose.yaml'],
                              'services': ['db'], 'images': {'db': 'sha256:old'}}]
        state['minikube'] = None
        def call(args, **kwargs):
            self.assertFalse(kwargs.get('mutate', False))
            if 'config' in args:
                return '{"services":{"db":{"image":"postgres:12.3"}}}'
            if args[-1] == 'postgres:12.3':
                return '[]'
            if args[-1] == 'sha256:old':
                return '[{"Id":"sha256:old"}]'
            raise AssertionError(args)
        with patch.object(self.lab, 'call', side_effect=call):
            self.lab.preflight(state, 'up')
        self.assertEqual(self.lab.retags, [('sha256:old', 'postgres:12.3')])

    def test_missing_volume_aborts_before_starting(self):
        (self.root / 'compose.yaml').write_text('services: {}')
        state = self.state()
        state['projects'] = [{'name': 'mep-local', 'files': ['compose.yaml'], 'services': ['db']}]
        state['minikube'] = None
        state['volumes'] = ['original-db-volume']
        def call(args, **kwargs):
            self.assertFalse(kwargs.get('mutate', False))
            if 'config' in args:
                return '{"services":{"db":{"image":"postgres:12.3"}}}'
            if 'volume' in args:
                raise mod.LabError('volume gone')
            raise AssertionError(args)
        with patch.object(self.lab, 'call', side_effect=call):
            with self.assertRaises(mod.LabError):
                self.lab.preflight(state, 'up')

    def test_down_reverse_order_and_preserves_data(self):
        lab = FakeLab(self.root, [])
        lab.lifecycle(self.state(), 'down')
        cmds = [c for c in lab.calls if 'compose' in c]
        self.assertEqual([c[3] for c in cmds], ['inventory-local', 'applcm-local', 'mep-local'])
        self.assertEqual(lab.calls[-1], ['minikube', '-p', 'minikube', 'stop'])
        self.assertFalse(any(x in c for c in lab.calls for x in ['-v', '--volumes', '--rmi', 'prune', 'delete', '--remove-orphans']))

    def test_up_detaches_peers_then_starts_cluster_then_compose(self):
        peer = container(self.root, 'kong', 'mep-local', ['compose.yaml'],
                         networks={'minikube': {'Aliases': ['kong-service']}})
        lab = FakeLab(self.root, [peer, container(self.root, 'minikube', running=False)])
        state = self.state()
        state['minikube_peers'] = [{'name': 'kong', 'project': 'mep-local', 'aliases': ['kong-service']}]
        lab.lifecycle(state, 'up')
        calls = lab.calls
        detach = next(i for i, c in enumerate(calls) if 'disconnect' in c)
        mini = calls.index(['minikube', '-p', 'minikube', 'start'])
        attach = next(i for i, c in enumerate(calls) if 'connect' in c)
        first_up = next(i for i, c in enumerate(calls) if 'compose' in c)
        self.assertLess(detach, mini)
        self.assertLess(mini, attach)
        self.assertLess(attach, first_up)
        self.assertIn('--alias', calls[attach])
        for c in calls[first_up:]:
            if 'compose' in c:
                self.assertIn('--no-build', c)
                self.assertIn('--wait', c)
                self.assertIn('never', c)

    def test_failure_does_not_start_downstream(self):
        lab = FakeLab(self.root, [])
        lab.skip_minikube = True
        lab.fail_on = 'applcm-local'
        with self.assertRaises(mod.LabError):
            lab.lifecycle(self.state(), 'up')
        self.assertFalse(any('inventory-local' in c for c in lab.calls))

    def test_skip_minikube_leaves_its_network_alone(self):
        lab = FakeLab(self.root, [])
        lab.skip_minikube = True
        lab.lifecycle(self.state(), 'stop')
        self.assertFalse(any('minikube' in c for c in lab.calls))

    def test_stopped_standalone_is_not_started(self):
        agent = container(self.root, 'mep-agent-test', running=False)
        lab = FakeLab(self.root, [agent])
        state = self.state()
        state['minikube'] = None
        state['standalone'] = [{'name': 'mep-agent-test', 'id': agent['Id'], 'running': False}]
        lab.lifecycle(state, 'up')
        self.assertFalse(any('mep-agent-test' in c for c in lab.calls))


if __name__ == '__main__':
    unittest.main()
