#!/usr/bin/env bash
set -Eeuo pipefail

readonly config_template=/etc/odoo/odoo.conf.template
readonly runtime_config=/tmp/odoo.conf
readonly master_password_file=/run/secrets/odoo_master_password

if [[ ! -r "$config_template" ]]; then
  echo "No se puede leer $config_template" >&2
  exit 1
fi

if [[ ! -r "$master_password_file" ]]; then
  echo "No se puede leer el secreto $master_password_file" >&2
  exit 1
fi

umask 077
cp "$config_template" "$runtime_config"
printf '\nadmin_passwd = %s\n' "$(tr -d '\r\n' < "$master_password_file")" >> "$runtime_config"

export ODOO_RC="$runtime_config"
exec /entrypoint.sh "$@"
