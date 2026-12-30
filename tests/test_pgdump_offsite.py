"""scripts/pgdump_offsite.sh against a fake rclone that stores objects in a directory."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "pgdump_offsite.sh"
FAKE_RCLONE = """#!/usr/bin/env bash
cmd=$1; shift
args=(); while [ $# -gt 0 ]; do case "$1" in --stats|--log-level) shift 2;; --*) shift;; *) args+=("$1"); shift;; esac; done
path() { printf '%s/%s' "$FAKE_B2" "${1#b2:}"; }
case "$cmd" in
  copyto)
    case "${args[1]}" in *"${FAIL_ON:-nothing-fails}"*) exit 1;; esac
    mkdir -p "$(dirname "$(path "${args[1]}")")"; cp "${args[0]}" "$(path "${args[1]}")"
    case "${args[1]}" in *"${CORRUPT:-nothing-corrupt}"*) echo x >> "$(path "${args[1]}")";; esac;;
  cat) cat "$(path "${args[0]}")";;
esac
"""


@pytest.fixture
def run(tmp_path):
    dumps, b2 = tmp_path / "dumps", tmp_path / "b2"
    dumps.mkdir()
    (dumps / "state.json").write_text("{}")
    for age, stamp in ((100, "20261229T0330Z"), (0, "20261230T0330Z")):
        for db in ("roma", "astrofin", "astrofin_db", "roma_test"):
            f = dumps / f"{db}-{stamp}.dump"
            f.write_text(f"{db} {stamp}")
            os.utime(f, (f.stat().st_atime, f.stat().st_mtime - age))
    rclone = tmp_path / "rclone"
    rclone.write_text(FAKE_RCLONE)
    rclone.chmod(0o755)
    creds = tmp_path / "creds.env"
    creds.write_text("B2_KEY_ID=test\nB2_APP_KEY=test\n")

    def _run(**env):
        proc = subprocess.run(
            ["bash", str(SCRIPT)],
            env={
                "PATH": os.environ["PATH"],
                "PGDUMP_DIR": str(dumps),
                "B2_CREDS": str(creds),
                "RCLONE": str(rclone),
                "OFFSITE_LOCK": str(tmp_path / "lock"),
                "FAKE_B2": str(b2),
                **env,
            },
            capture_output=True,
            text=True,
        )
        copied = sorted(p.name for p in b2.rglob("*.dump")) if b2.exists() else []
        return proc, json.loads((dumps / "offsite_state.json").read_text()), copied

    _run.dumps = dumps
    return _run


def test_copies_newest_dump_of_every_production_database(run):
    proc, state, copied = run()
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert copied == [f"{db}-20261230T0330Z.dump" for db in ("astrofin", "astrofin_db", "roma")]
    assert state["last_result"] == "ok"
    assert state["last_success_ts"] == state["last_attempt_ts"]
    assert state["bytes"] == sum((run.dumps / name).stat().st_size for name in copied)


@pytest.mark.parametrize("env", [{"FAIL_ON": "astrofin-2026"}, {"CORRUPT": "astrofin-2026"}])
def test_one_bad_database_fails_the_run_but_not_the_others(run, env):
    proc, state, copied = run(**env)
    assert proc.returncode == 1
    assert state["last_result"] == "fail"
    assert state["last_success_ts"] == 0
    assert {"roma-20261230T0330Z.dump", "astrofin_db-20261230T0330Z.dump"} <= set(copied)


def test_missing_dump_fails_the_run(run):
    for f in run.dumps.glob("astrofin-*.dump"):
        f.unlink()
    proc, state, _ = run()
    assert proc.returncode == 1
    assert state["last_result"] == "fail"
