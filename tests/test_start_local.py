"""The Windows launcher must not select an older running server."""

from contextlib import closing
import socket
from unittest.mock import patch, Mock

from scripts import start_local


def test_launch_uses_a_different_loopback_port_and_project_root():
    with closing(socket.socket()) as previous:
        previous.bind(("127.0.0.1", 0))
        previous.listen()
        port = start_local.free_port()
        assert port != previous.getsockname()[1]
        with patch.object(start_local.subprocess, "Popen") as popen, patch.object(
            start_local, "check_server"
        ) as ready:
            popen.return_value.poll.return_value = None
            child = start_local.serve(port)
            assert child == popen.return_value
            ready.assert_called_once_with(port)
            args = popen.call_args.args[0]
            assert args[args.index("--server.port") + 1] == str(port)
            assert args[args.index("--server.address") + 1] == "127.0.0.1"
            assert popen.call_args.kwargs["cwd"] == start_local.ROOT
            child.terminate.assert_not_called()


def test_failed_start_never_opens_an_old_browser_session():
    child = Mock()
    child.poll.return_value = 1
    with patch.object(start_local.subprocess, "Popen", return_value=child), patch.object(
        start_local, "check_server"
    ) as ready:
        try:
            start_local.serve(8501)
        except SystemExit as error:
            assert "stopped" in str(error)
        else:
            raise AssertionError("Ignored a startup failure")
        ready.assert_not_called()
        child.terminate.assert_not_called()
