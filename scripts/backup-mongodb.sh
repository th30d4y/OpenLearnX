#!/usr/bin/env bash
set -euo pipefail
umask 077

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
backup_dir="${1:?Usage: bash scripts/backup-mongodb.sh /path/to/private-backups}"
mkdir -p -- "$backup_dir"
backup_dir="$(cd -- "$backup_dir" && pwd)"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
archive="$(mktemp "$backup_dir/openlearnx-$stamp-XXXXXXXX")"
trap 'rm -f -- "$archive"' EXIT

cd -- "$repo_root"
docker compose exec -T mongodb sh -c '
    exec mongodump --quiet --db openlearnx --archive --gzip \
        --authenticationDatabase admin \
        --username "$MONGO_INITDB_ROOT_USERNAME" \
        --password "$MONGO_INITDB_ROOT_PASSWORD"
' > "$archive"
test -s "$archive"
mv -- "$archive" "$archive.archive.gz"
trap - EXIT
printf '%s\n' "$archive.archive.gz"
