#!/bin/sh
set -eu
export JWT_PUBLIC_KEY="$(cat /opt/user-mgmt/keys/public.pem)"
export JWT_ENCRYPTED_PRIVATE_KEY="$(cat /opt/user-mgmt/keys/encrypted-private.pem)"
export JWT_ENCRYPT_PASSWORD="${JWT_ENCRYPT_PASSWORD:?Missing JWT_ENCRYPT_PASSWORD}"
exec java ${JAVA_OPTS:--Xms128m -Xmx512m} -jar /opt/user-mgmt/app.jar
