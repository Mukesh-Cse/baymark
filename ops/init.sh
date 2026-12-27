#!/bin/sh
set -eu
umask 077
set -C
{
  for key in DB_ROOT_PASSWORD DB_PASSWORD ADMIN_PASSWORD OPERATOR_PASSWORD; do
    printf '%s=%s\n' "$key" "$(openssl rand -hex 24)"
  done
  printf 'SECURE_COOKIE=0\n'
} > .env
