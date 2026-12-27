#!/usr/bin/env bash
# Executed on a prepared SSM managed instance as root, from a versioned release directory.
set -euo pipefail
umask 077
export AWS_DEFAULT_REGION=eu-north-1
: "${1:?version}" "${2:?registry}" "${3:?secret ID}" "${4:?log group}"
[[ "$1" =~ ^[0-9a-f]{40}$ ]]
aws secretsmanager get-secret-value --secret-id "$3" --query SecretString --output text |
 python3 -c 'import json,sys,re
d=json.load(sys.stdin)
for key in ["DB_PASSWORD","DB_ROOT_PASSWORD","OPERATOR_PASSWORD","ADMIN_PASSWORD"]:
 assert re.fullmatch("[0-9a-f]{48,128}",d[key])
 print(key+"="+d[key])' > .env
printf 'SECURE_COOKIE=1\nBIND_ADDRESS=0.0.0.0\nIMAGE_PREFIX=%s/baymark\nVERSION=%s\nLOG_GROUP=%s\n' "$2" "$1" "$4" >> .env
aws ecr get-login-password | docker login --username AWS --password-stdin "$2"
chmod 755 ops/db-init.sh
export COMPOSE_FILE=compose.yaml:ops/aws-logs.yaml
docker compose pull
docker compose up --wait --wait-timeout 180 -d --no-build
curl -fsS --retry 5 --retry-connrefused http://127.0.0.1:3100/api/health/ready
ln -sfn "$PWD" /opt/baymark/current
