#!/bin/sh
# Creates a new verification database. Never overwrites or drops a pre-existing database.
set -eu
archive=${1:?supply archive}
sha256sum -c "$archive.sha256"
name="verify_$(date +%s)_$$"
docker compose exec -T db createdb -U bootstrap -O baymark "$name"
trap 'docker compose exec -T db dropdb -U bootstrap "$name"' EXIT
docker compose exec -T db pg_restore -U bootstrap --exit-on-error --single-transaction --dbname="$name" < "$archive"
docker compose exec -T db psql -U baymark -d "$name" -v ON_ERROR_STOP=1 -c 'SELECT version FROM active; SELECT count(*) AS batches FROM batches; SELECT count(*) AS restored_sessions FROM sessions;'
