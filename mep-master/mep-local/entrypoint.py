"""Configure immutable app templates, preserving all state in /usr/mep."""
import json
import os
from pathlib import Path
import re
import shutil
import socket
import sys

os.umask(0o027)
module = os.environ["MEP_MODULE"]
root = Path("/usr/mep")
for name in ("conf", "log", "data", "ssl", "keys", "cprop", "sprop", "wprop", "wnprop", "mprop"):
    (root / name).mkdir(exist_ok=True)
shutil.copytree("/opt/mep/conf", root / "conf", dirs_exist_ok=True)


def configure(values):
    path = root / "conf/app.conf"
    content = path.read_text()
    for key, value in values.items():
        pattern = r"(?mi)^" + re.escape(key) + r"\s*=.*$"
        line = f"{key} = {value}"
        if re.search(pattern, content):
            content = re.sub(pattern, lambda _: line, content)
        else:
            # Global options must precede [prod]/[dev] sections.
            content = line + "\n" + content
    path.write_text(content)


if module in ("mepserver", "mepauth"):
    secrets = json.loads(Path("/run/secrets/bootstrap").read_text())
    if module == "mepserver":
        shutil.copyfile("/run/secrets/gateway_cert", root / "ssl/trust.cer")
        configure({"httpaddr": "0.0.0.0", "http_protocol": "http", "ssl_enabled": "false",
                   "ssl_mode": "0", "apigw_host": "kong-service", "apigw_port": "8001"})
        (root / "conf/mep/config.yaml").write_text(
            "dnsAgent:\n  type: all\n  endPoint:\n    address:\n"
            "      host: dns-server\n      port: 8080\ndataplane:\n  type: none\n")
        os.environ["ROOT_KEY"] = secrets["root_key"]
        os.environ["TLS_KEY"] = secrets["tls_password"]
    else:
        configure({"httpaddr": "0.0.0.0", "httpport": "8090", "EnableHTTP": "true",
                   "EnableHTTPS": "false", "HttpProtocol": "http", "HTTPSAddr": "mepauth",
                   "apigw_host": "kong-service", "apigw_port": "8001", "server_name": "edgegallery",
                   "mepserver_host": "mepserver", "db_name": "kong", "db_user": "kong",
                   "db_passwd": secrets["db_password"], "db_host": "postgres-db"})
        properties = {"KEY_COMPONENT": secrets["auth_root_key"],
                      "JWT_PRIVATE_KEY": secrets["jwt_password"],
                      "APP_INST_ID": secrets["app_id"], "ACCESS_KEY": secrets["ak"],
                      "SECRET_KEY": secrets["sk"]}
        (root / "mprop/mepauth.properties").write_text(
            "".join(f"{k}={v}\n" for k, v in properties.items()))
        for name in ("jwt_publickey", "jwt_encrypted_privatekey"):
            shutil.copyfile("/run/secrets/" + name, root / "keys" / name)
elif module == "healthcheck":
    # Other source components call this port directly (original K8s NodePort).
    configure({"httpaddr": "0.0.0.0", "httpport": "32759", "runmode": "prod"})
    if not os.environ.get("LOCAL_IP"):
        os.environ["LOCAL_IP"] = socket.gethostbyname(socket.gethostname())
elif module == "healthcheck-m":
    configure({"httpaddr": "0.0.0.0", "httpport": "9529", "runmode": "prod"})

os.execv("/opt/mep/app", ["/opt/mep/app"] + sys.argv[1:])
