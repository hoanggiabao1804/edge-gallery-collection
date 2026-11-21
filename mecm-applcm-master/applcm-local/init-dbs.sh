#!/bin/sh
set -eu
for db in lcmcontrollerdb k8splugindb rescontrollerdb osplugindb; do
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
    -c "CREATE DATABASE $db OWNER $POSTGRES_USER"
done
