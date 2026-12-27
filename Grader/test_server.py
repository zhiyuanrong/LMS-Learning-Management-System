import json
import subprocess
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

from server import Handler, HTTPServer, Unavailable, create_command, grade


class WorkerTests(unittest.TestCase):
    def test_container_limits(self):
        args = create_command("test-container", "runsc")
        for flag, value in [
            ("--runtime", "runsc"), ("--network", "none"),
            ("--memory", "128m"), ("--memory-swap", "128m"),
            ("--cpus", "0.5"), ("--pids-limit", "32"),
            ("--cap-drop", "ALL"), ("--user", "65534:65534"),
            ("--log-driver", "none"), ("--pull=never", None),
            ("--read-only", None),
        ]:
            self.assertIn(flag, args)
            if value is not None:
                self.assertEqual(args[args.index(flag) + 1], value)
        for unsafe in ["--privileged", "--volume", "--mount", "--publish"]:
            self.assertNotIn(unsafe, args)

    @patch("server.capture", return_value=False)
    @patch("server.control")
    def test_cleanup_after_failure(self, control, capture):
        control.return_value = subprocess.CompletedProcess([], 0, b"", b"")
        self.assertFalse(grade("print(1)"))
        name = control.call_args_list[0].args[0][3]
        self.assertEqual(control.call_args_list[-1].args[0], ["docker", "rm", "-f", name])

    @patch("server.capture", side_effect=Unavailable("offline"))
    @patch("server.control")
    def test_cleanup_after_error(self, control, capture):
        control.return_value = subprocess.CompletedProcess([], 0, b"", b"")
        with self.assertRaises(Unavailable):
            grade("print(1)")
        self.assertEqual(control.call_args_list[-1].args[0][:3], ["docker", "rm", "-f"])

    @patch("server.control")
    def test_create_fails_closed(self, control):
        control.return_value = subprocess.CompletedProcess([], 1, b"", b"")
        with self.assertRaises(Unavailable):
            grade("print(1)")

    def test_http_contract(self):
        # Test the handler without calling Docker. A real TCP listener may be
        # restricted in automated environments, so exercise it with in-memory streams.
        import io
        from types import SimpleNamespace
        def request(token, payload):
            body = json.dumps(payload).encode()
            handler = Handler.__new__(Handler)
            handler.path = "/grade"
            handler.server = SimpleNamespace(token="a" * 64, runtime="runc")
            handler.headers = {"Authorization": "Bearer " + token,
                               "Content-Length": str(len(body))}
            handler.rfile = io.BytesIO(body)
            with patch.object(handler, "reply") as reply:
                handler.do_POST()
                return reply.call_args.args
        with patch("server.grade", return_value=True) as worker:
            self.assertEqual(request("bad", {"program": "print(1)"})[0], 401)
            worker.assert_not_called()
            self.assertEqual(request("a" * 64, {"program": "print(1)"}), (200, {"passed": True}))
            self.assertEqual(request("a" * 64, {"program": None})[0], 400)
        with patch("server.grade", side_effect=Unavailable("offline")):
            self.assertEqual(request("a" * 64, {"program": "print(1)"})[0], 503)

    def test_worker_uses_project_execution_image(self):
        import server
        args = create_command("test-container", "runc")
        self.assertIn(server.IMAGE, args)
        self.assertEqual(args[-4:], ["python", "-I", "-B", "-"])

    def test_quick_smoke_uses_http_client_when_requested(self):
        import os
        from smoke import run_smoke
        with patch.dict(os.environ, {"LMS_DOCKER_GRADER_URL": "http://127.0.0.1:8765"}):
            with patch("smoke.grade_source", side_effect=[True, False, False, False, False, True]) as client:
                with patch("smoke.grade") as direct:
                    run_smoke(quick=True, http=True)
                self.assertEqual(client.call_count, 6)
                direct.assert_not_called()

    def test_quick_smoke_reports_failed_check(self):
        from smoke import run_smoke
        with patch("smoke.grade", return_value=False):
            with self.assertRaisesRegex(AssertionError, "correct answer"):
                run_smoke(quick=True)
