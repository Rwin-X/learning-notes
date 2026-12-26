#!/bin/sh
# Daily PostgreSQL dump, keeps 14 days. Run from the compose folder.
set -eu
mkdir -p backups
file="backups/botdb-$(date +%F).sql.gz"
docker compose exec -T db pg_dump -U bot botdb > "$file.sql"
gzip -c "$file.sql" > "$file"
rm "$file.sql"
find backups -name '*.sql.gz' -mtime +14 -delete
