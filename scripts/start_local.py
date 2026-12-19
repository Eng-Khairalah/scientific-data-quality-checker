"""Start this checkout on an unused loopback port, leaving older servers alone."""

import argparse
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import socket
import subprocess
import sys
import time
import webbrowser

from sdqc import APP_MILESTONE, APP_VERSION
from scripts.check_local import check_server

ROOT = Path(__file__).resolve().parents[1]


def mismatches() -> list[str]:
    missing = []
    for line in (ROOT / "requirements-win-py311.lock").read_text("utf-8").splitlines():
        package, pin = line.split("==")
        try:
            installed = version(package)
        except PackageNotFoundError:
            installed = None
        if installed != pin:
            missing.append(package)
    return missing


def check_environment(install: bool) -> None:
    if sys.version_info[:2] != (3, 11) or sys.maxsize <= 2**32:
        raise SystemExit("Use 64-bit Python 3.11. See README.md for the interpreter-path option.")
    local = ROOT / ".venv"
    if install and (sys.prefix == sys.base_prefix or Path(sys.prefix).resolve() != local
                    or not (local / "pyvenv.cfg").is_file()):
        raise SystemExit("Installation requires this project's own .venv. Extract to a fresh folder.")
    missing = mismatches()
    if install and missing:
        print("Installing locked dependencies in .venv ...", flush=True)
        _pip("install", "-r", "requirements-win-py311.lock")
        missing = mismatches()
    if missing:
        raise SystemExit("Install the locked versions of " + ", ".join(missing))
    _pip("check")


def _pip(*args: str) -> None:
    try:
        subprocess.run([sys.executable, "-I", "-m", "pip", "--isolated", *args],
                       check=True, cwd=ROOT)
    except subprocess.CalledProcessError as error:
        raise SystemExit(
            f"Dependency {args[0]} failed. Check package access and the .venv setup in README.md."
        ) from error


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def serve(port: int) -> subprocess.Popen:
    args = [sys.executable, "-m", "streamlit", "run", "app.py", "--server.address",
            "127.0.0.1", "--server.port", str(port), "--server.headless", "true",
            "--browser.serverPort", str(port)]
    process = subprocess.Popen(args, cwd=ROOT)
    try:
        for _ in range(120):
            if process.poll() is not None:
                raise SystemExit("Server stopped during startup. Try a new port.")
            try:
                check_server(port)
            except OSError:
                time.sleep(0.25)
            else:
                return process
        raise SystemExit("Server did not become ready. Review the startup messages.")
    except BaseException:
        stop(process)
        raise


def stop(process: subprocess.Popen) -> None:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", action="store_true", help="Install missing pins in .venv.")
    args = parser.parse_args()
    check_environment(args.install)
    port = free_port()
    process = serve(port)
    try:
        url = f"http://127.0.0.1:{port}/"
        print(f"SDQC {APP_MILESTONE} v{APP_VERSION} at {url}", flush=True)
        print("Save your downloads before pressing Ctrl+C to stop.", flush=True)
        webbrowser.open_new_tab(url)
        raise SystemExit(process.wait())
    except KeyboardInterrupt:
        pass
    finally:
        stop(process)


if __name__ == "__main__":
    main()
