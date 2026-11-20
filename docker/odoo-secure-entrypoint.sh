#!/usr/bin/env bash
set -Eeuo pipefail

readonly config_template=/etc/odoo/odoo.conf.template
readonly runtime_config=/tmp/odoo.conf
readonly master_password_file=/run/secrets/odoo_master_password
readonly db_password_file="${PASSWORD_FILE:-/run/secrets/postgresql_password}"

if [[ ! -r "$config_template" ]]; then
  echo "No se puede leer $config_template" >&2
  exit 1
fi

if [[ ! -r "$master_password_file" ]]; then
  echo "No se puede leer el secreto $master_password_file" >&2
  exit 1
fi

if [[ ! -r "$db_password_file" ]]; then
  echo "No se puede leer el secreto $db_password_file" >&2
  exit 1
fi

umask 077
cp "$config_template" "$runtime_config"
{
  printf '\nadmin_passwd = %s\n' "$(tr -d '\r\n' < "$master_password_file")"
  printf 'db_host = %s\n' "${HOST:-db}"
  printf 'db_port = %s\n' "${PORT:-5432}"
  printf 'db_user = %s\n' "${USER:-odoo}"
  printf 'db_password = %s\n' "$(tr -d '\r\n' < "$db_password_file")"
} >> "$runtime_config"

export ODOO_RC="$runtime_config"
exec /entrypoint.sh "$@"
