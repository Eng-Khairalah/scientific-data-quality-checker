"""Check a running SDQC Streamlit server over loopback without using a proxy."""

import argparse
from http.client import HTTPConnection


def check_server(port: int) -> None:
    for path in ("/_stcore/health", "/"):
        connection = HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            connection.request("GET", path)
            response = connection.getresponse()
            content = response.read()
            if response.status != 200:
                raise SystemExit(f"Unexpected HTTP {response.status} for {path}")
            if path == "/" and b"<html" not in content.lower():
                raise SystemExit("The root response did not contain HTML.")
            if path == "/_stcore/health" and content.strip() != b"ok":
                raise SystemExit("The health response was not ready.")
            print(f"GET http://127.0.0.1:{port}{path}  HTTP {response.status}")
        finally:
            connection.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8501)
    args = parser.parse_args()
    try:
        check_server(args.port)
    except OSError as error:
        raise SystemExit(f"Could not reach the local server: {error}") from error
