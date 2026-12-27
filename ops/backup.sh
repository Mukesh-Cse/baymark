#!/bin/sh
# Use a directory on an encrypted filesystem. Keep this archive off the application host.
set -eu
umask 077
dir=${1:?supply backup destination}
mkdir -p "$dir"
out="$dir/baymark-$(date -u +%Y%m%dT%H%M%SZ).dump"
set -C
docker compose exec -T db pg_dump -U bootstrap --format=custom --exclude-table-data=public.sessions baymark > "$out"
docker compose exec -T db pg_restore --list < "$out" >/dev/null
sha256sum "$out" > "$out.sha256"
printf '%s\n' "$out"
