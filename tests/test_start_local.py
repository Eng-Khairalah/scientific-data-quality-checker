"""The Windows launcher must not select an older running server."""

from contextlib import closing
import socket
import subprocess
import sys
from unittest.mock import patch, Mock

import pytest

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


def test_default_port_and_ordered_fallback():
    with patch.object(start_local.socket, "socket") as factory:
        bind = factory.return_value.__enter__.return_value.bind
        assert start_local.free_port() == 8501
        bind.assert_called_once_with(("127.0.0.1", 8501))
        bind.side_effect = [OSError(), OSError(), None]
        assert start_local.free_port() == 8503


def test_manual_preference_and_unavailable_port_range():
    with socket.socket() as previous:
        previous.bind(("127.0.0.1", 0))
        port = previous.getsockname()[1]
        if port < 65535:
            assert start_local.free_port(port) > port
    with patch.object(start_local.socket, "socket") as factory:
        bind = factory.return_value.__enter__.return_value.bind
        bind.side_effect = OSError()
        with pytest.raises(SystemExit, match="No available port"):
            start_local.free_port(65535)
        bind.assert_called_once_with(("127.0.0.1", 65535))
    for invalid in (0, 1023, 65536):
        with pytest.raises(SystemExit, match="1024"):
            start_local.free_port(invalid)


def test_unconfirmed_listener_stops_only_our_child_without_navigation():
    child = Mock(pid=1234)
    child.poll.return_value = None
    with (patch.object(sys, "argv", ["start_local", "--port", "8650"]),
          patch.object(start_local, "check_environment"),
          patch.object(start_local, "free_port", return_value=8651) as choose,
          patch.object(start_local, "serve", return_value=child),
          patch.object(start_local, "verify_listener", side_effect=SystemExit("unconfirmed")),
          patch.object(start_local.webbrowser, "open_new_tab") as navigate):
        with pytest.raises(SystemExit, match="unconfirmed"):
            start_local.main()
        choose.assert_called_once_with(8650)
        child.terminate.assert_called_once()
        navigate.assert_not_called()


def test_redirector_check_fails_closed_on_windows_timeout(monkeypatch):
    monkeypatch.setenv("SystemRoot", "Windows")
    with (patch.object(sys, "platform", "win32"),
          patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("probe", 20))):
        with pytest.raises(SystemExit, match="Cannot confirm"):
            start_local.verify_listener(Mock(pid=1234), 8501)


def test_browser_failure_prints_current_address_and_keeps_serving(capsys):
    child = Mock()
    child.wait.return_value = 0
    with (patch.object(sys, "argv", ["start_local"]),
          patch.object(start_local, "check_environment"),
          patch.object(start_local, "free_port", return_value=8503),
          patch.object(start_local, "serve", return_value=child),
          patch.object(start_local, "verify_listener") as verify,
          patch.object(start_local.webbrowser, "open_new_tab", return_value=False) as navigate):
        with pytest.raises(SystemExit) as end:
            start_local.main()
        assert end.value.code == 0
        verify.assert_called_once_with(child, 8503)
        navigate.assert_called_once_with("http://127.0.0.1:8503/")
        child.wait.assert_called_once_with()
        output = capsys.readouterr().out
        assert "8501 is unavailable" in output and "Port 8503" in output
        assert "http://127.0.0.1:8503/" in output and "Open the address" in output
