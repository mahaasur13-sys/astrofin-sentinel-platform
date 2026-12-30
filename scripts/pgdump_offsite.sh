#!/usr/bin/env bash
# Offsite copy of the newest dump of each database + state.json to Backblaze B2 (S3 API).
# Credentials come from a 600 root file via env only — never argv, never logs.
set -euo pipefail

CREDS=${B2_CREDS:-/root/.sealed/b2-pgdump.env}
OUT_DIR=${PGDUMP_DIR:-/root/.sealed/pgdump}
STATE="$OUT_DIR/offsite_state.json"
LOCK_FILE=${OFFSITE_LOCK:-/run/pgdump_offsite.lock}
BUCKET=${B2_BUCKET:-astrofin-mx13}
ENDPOINT=${B2_ENDPOINT:-https://s3.us-east-005.backblazeb2.com}
REGION=${B2_REGION:-us-east-005}
RCLONE=${RCLONE:-/usr/local/bin/rclone}
PREFIX=pgdump
DBS=${OFFSITE_DBS:-roma astrofin astrofin_db}  # roma_test holds only test data

log() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }

write_state() {
  python3 - "$STATE" "$1" "$2" "$3" <<'PY'
import json, os, sys, time

path, result, nbytes, obj = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
try:
    prev = json.load(open(path))
except Exception:
    prev = {}
now = int(time.time())
state = {
    "last_attempt_ts": now,
    "last_success_ts": now if result == "ok" else prev.get("last_success_ts", 0),
    "last_result": result,
    "bytes": nbytes,
    "object": obj,
}
tmp = path + ".tmp"
with open(tmp, "w") as f:
    json.dump(state, f)
    f.flush()
    os.fsync(f.fileno())
os.replace(tmp, path)
PY
  chmod 600 "$STATE" 2>/dev/null || true
}

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  log "another offsite run holds the lock — skipping"
  exit 0
fi

if [ ! -r "$CREDS" ]; then
  log "creds file not readable: $CREDS"
  write_state fail 0 ""
  exit 1
fi
set -a
# shellcheck disable=SC1090
. "$CREDS"
set +a
export RCLONE_CONFIG_B2_TYPE=s3 \
  RCLONE_CONFIG_B2_PROVIDER=Other \
  RCLONE_CONFIG_B2_ENDPOINT="$ENDPOINT" \
  RCLONE_CONFIG_B2_REGION="$REGION" \
  RCLONE_CONFIG_B2_ACCESS_KEY_ID="$B2_KEY_ID" \
  RCLONE_CONFIG_B2_SECRET_ACCESS_KEY="$B2_APP_KEY" \
  RCLONE_CONFIG_B2_NO_CHECK_BUCKET=true

ym=$(date -u +%Y/%m)

# Copy one dump and read it back from B2; prints its size on success.
copy_dump() {
  local dump="$1" key size sha remote_sha
  key="$PREFIX/$ym/$(basename "$dump")"
  size=$(stat -c %s "$dump")
  sha=$(sha256sum "$dump" | cut -d' ' -f1)
  log "offsite start file=$(basename "$dump") size=$size sha256=$sha target=b2:$BUCKET/$key" >&2
  if ! "$RCLONE" copyto --checksum --stats 0 --log-level ERROR "$dump" "b2:$BUCKET/$key"; then
    log "result=fail stage=upload file=$(basename "$dump")" >&2
    return 1
  fi
  remote_sha=$("$RCLONE" cat "b2:$BUCKET/$key" 2>/dev/null | sha256sum | cut -d' ' -f1 || true)
  if [ "$remote_sha" != "$sha" ]; then
    log "result=fail stage=verify file=$(basename "$dump") remote_sha256=$remote_sha local_sha256=$sha" >&2
    return 1
  fi
  log "result=ok file=$(basename "$dump") bytes=$size sha256=$sha object=b2:$BUCKET/$key" >&2
  printf '%s' "$size"
}

# One failed database must not stop the others, but it does fail the run.
ok=1 total=0 objects=""
for db in $DBS; do
  # The digit keeps "astrofin" from matching astrofin_db dumps.
  dump=$(ls -1t "$OUT_DIR/$db"-[0-9]*.dump 2>/dev/null | head -1 || true)
  if [ -z "$dump" ]; then
    log "result=fail stage=find no $db-*.dump in $OUT_DIR"
    ok=0
    continue
  fi
  if size=$(copy_dump "$dump"); then
    total=$((total + size))
    objects="${objects:+$objects }$PREFIX/$ym/$(basename "$dump")"
  else
    ok=0
  fi
done

if ! "$RCLONE" copyto --checksum --stats 0 --log-level ERROR "$OUT_DIR/state.json" "b2:$BUCKET/$PREFIX/$ym/state.json"; then
  log "result=fail stage=upload file=state.json"
  ok=0
fi

if [ "$ok" -ne 1 ]; then
  write_state fail "$total" "$objects"
  log "run result=fail bytes=$total"
  exit 1
fi
write_state ok "$total" "$objects"
log "run result=ok bytes=$total"
