"""Run the actual Windows entry point without opening a browser or installing packages."""

import os
import shutil
import subprocess
import sys
from unittest.mock import patch

import pytest

from scripts import start_local


def _launch(folder, candidate):
    for name in ("START_SDQC.cmd", "scripts/start_local.py", "scripts/check_local.py",
                 "sdqc/__init__.py"):
        path = folder / name
        path.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(start_local.ROOT / name, path)
    return subprocess.run(
        ["cmd.exe", "/d", "/c", "START_SDQC.cmd", "--help"], cwd=folder,
        env=dict(os.environ, SDQC_PYTHON=str(candidate)), input=b"\n", timeout=90,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )


@pytest.mark.skipif(sys.platform != "win32", reason="Windows command script")
def test_explicit_path_creates_then_prefers_the_existing_environment(tmp_path):
    folder = tmp_path / "SDQC test copy"
    result = _launch(folder, sys._base_executable)
    assert result.returncode == 0 and b"--install" in result.stdout
    config = folder / ".venv" / "pyvenv.cfg"
    before = config.stat().st_mtime_ns
    result = _launch(folder, folder / "absent.exe")
    assert result.returncode == 0 and config.stat().st_mtime_ns == before


@pytest.mark.skipif(sys.platform != "win32", reason="Windows command script")
def test_unavailable_interpreter_and_partial_environment_are_safe(tmp_path):
    result = _launch(tmp_path, tmp_path / "absent.exe")
    assert result.returncode and b"64-bit Python 3.11" in result.stdout
    local = tmp_path / ".venv"
    assert not local.exists()
    local.mkdir()
    marker = local / "owned.txt"
    marker.write_text("keep")
    result = _launch(tmp_path, sys._base_executable)
    assert result.returncode and b"preserved" in result.stdout
    assert list(local.iterdir()) == [marker] and marker.read_text() == "keep"


def test_install_requires_a_real_project_environment(tmp_path):
    with patch.object(start_local, "ROOT", tmp_path), patch.object(start_local, "_pip") as pip:
        with pytest.raises(SystemExit, match="own .venv"):
            start_local.check_environment(True)
        pip.assert_not_called()


def test_install_uses_the_complete_lock_only_when_needed(tmp_path):
    local = tmp_path.resolve() / ".venv"
    local.mkdir()
    (local / "pyvenv.cfg").touch()
    with (patch.object(start_local, "ROOT", tmp_path.resolve()),
          patch.object(sys, "prefix", str(local)), patch.object(start_local, "_pip") as pip,
          patch.object(start_local, "mismatches", side_effect=[["missing"], [], []])):
        start_local.check_environment(True)
        start_local.check_environment(True)
        assert [c.args for c in pip.call_args_list] == [
            ("install", "-r", "requirements-win-py311.lock"), ("check",), ("check",),
        ]
