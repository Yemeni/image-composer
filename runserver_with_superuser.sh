#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$ROOT_DIR/mysite"

ENV_FILE=${WAGTAIL_ENV_FILE:-$ROOT_DIR/.env}

if [[ ! -f "$ENV_FILE" ]]; then
    echo "Environment file '$ENV_FILE' not found" >&2
    exit 1
fi

set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

EMAIL=${WAGTAIL_SUPERUSER_EMAIL:-}
PASSWORD=${WAGTAIL_SUPERUSER_PASSWORD:-}
USERNAME=${WAGTAIL_SUPERUSER_USERNAME:-}
FIRST_NAME=${WAGTAIL_SUPERUSER_FIRST_NAME:-}
LAST_NAME=${WAGTAIL_SUPERUSER_LAST_NAME:-}
GROUPS=${WAGTAIL_SUPERUSER_GROUPS:-}
RUNSERVER_ADDR=${WAGTAIL_RUNSERVER_ADDR:-0.0.0.0:8000}

if [[ -z "$EMAIL" || -z "$PASSWORD" ]]; then
    echo "WAGTAIL_SUPERUSER_EMAIL and WAGTAIL_SUPERUSER_PASSWORD must be set" >&2
    exit 1
fi

cd "$PROJECT_DIR"

CREATE_CMD=(python manage.py create_wagtail_user --email "$EMAIL" --password "$PASSWORD" --superuser)

if [[ -n "$USERNAME" ]]; then
    CREATE_CMD+=(--username "$USERNAME")
fi

if [[ -n "$FIRST_NAME" ]]; then
    CREATE_CMD+=(--first-name "$FIRST_NAME")
fi

if [[ -n "$LAST_NAME" ]]; then
    CREATE_CMD+=(--last-name "$LAST_NAME")
fi

if [[ -n "$GROUPS" ]]; then
    # shellcheck disable=SC2206
    GROUP_ARRAY=($GROUPS)
    CREATE_CMD+=(--groups "${GROUP_ARRAY[@]}")
fi

"${CREATE_CMD[@]}"

exec python manage.py runserver "$RUNSERVER_ADDR"
