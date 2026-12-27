#!/usr/bin/env bash
# Only run in an authorised environment with an OIDC deployment role.
set -euo pipefail
: "${GITHUB_SHA:?}" "${BUCKET:?}" "${INSTANCE:?}" "${REGISTRY:?}" "${SECRET_ID:?}" "${LOG_GROUP:?}"
for v in "$BUCKET" "$INSTANCE" "$REGISTRY" "$SECRET_ID" "$LOG_GROUP";do
  [[ "$v" =~ ^[A-Za-z0-9./:_-]+$ ]]
done
[[ "$GITHUB_SHA" =~ ^[0-9a-f]{40}$ ]]
tar czf release.tar.gz compose.yaml ops/release.sh ops/aws-logs.yaml ops/db-init.sh
key="s3://$BUCKET/baymark/$GITHUB_SHA.tar.gz"
aws s3 cp release.tar.gz "$key" --sse AES256
digest=$(sha256sum release.tar.gz | cut -d' ' -f1)
commands=$(jq -n --arg cmd "set -eu
umask 077
export AWS_DEFAULT_REGION=eu-north-1
mkdir -p /opt/baymark/$GITHUB_SHA
cd /opt/baymark/$GITHUB_SHA
aws s3 cp '$key' release.tar.gz
echo '$digest  release.tar.gz' | sha256sum -c -
tar -xzf release.tar.gz
bash ops/release.sh '$GITHUB_SHA' '$REGISTRY' '$SECRET_ID' '$LOG_GROUP'" '{commands:[$cmd]}')
id=$(aws ssm send-command --instance-ids "$INSTANCE" --document-name AWS-RunShellScript --parameters "$commands" --query Command.CommandId --output text)
for i in {1..100}; do
 status=$(aws ssm get-command-invocation --command-id "$id" --instance-id "$INSTANCE" --query Status --output text || true)
 case "$status" in
 Success) exit 0 ;;
 Failed|Cancelled|TimedOut) echo "SSM command $id failed"; exit 1 ;;
 esac
 sleep 6
done
exit 1
