"""Local development runner. Do not expose directly to students or the internet."""
import hmac
import json
import os
import selectors
import subprocess
import tempfile
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer

IMAGE = os.environ.get("LMS_GRADER_IMAGE", "lms-python-grader:local")
MAX_REQUEST = 128 * 1024
MAX_OUTPUT = 16 * 1024
TIME_LIMIT = 5
PASSED = b"LMS_CHECKS_PASSED\n"


class Unavailable(Exception):
    pass


def create_command(name, runtime):
    return [
        "docker", "create", "--name", name, "--label", "lms.local-grader=true",
        "--pull=never", "--runtime", runtime, "--interactive",
        "--network", "none", "--memory", "128m", "--memory-swap", "128m",
        "--cpus", "0.5", "--pids-limit", "32", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges=true", "--user", "65534:65534",
        "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777",
        "--ulimit", "fsize=1048576:1048576", "--ulimit", "nofile=64:64",
        "--log-driver", "none", "--workdir", "/tmp",
        "--env", "HOME=/tmp", IMAGE, "python", "-I", "-B", "-"
    ]


def control(args, timeout=5):
    try:
        return subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Unavailable("Docker is unavailable.") from exc


def capture(name, input_file):
    """Bound the output in host memory and terminate the attach client on timeout."""
    try:
        with subprocess.Popen(["docker", "start", "-ai", name], stdin=input_file,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as proc:
            try:
                with selectors.DefaultSelector() as selector:
                    selector.register(proc.stdout, selectors.EVENT_READ)
                    end = time.monotonic() + TIME_LIMIT
                    output = bytearray()
                    while True:
                        remaining = end - time.monotonic()
                        if remaining <= 0 or not selector.select(remaining):
                            return False
                        chunk = os.read(proc.stdout.fileno(), 4096)
                        if not chunk:
                            break
                        output.extend(chunk)
                        if len(output) > MAX_OUTPUT:
                            return False
                    code = proc.wait(timeout=max(0.01, end - time.monotonic()))
                    # Distinguish a failed Docker start from a failed Python submission.
                    state = control(["docker", "inspect", "--format",
                                     "{{.State.Status}}", name])
                    if state.returncode != 0 or state.stdout.strip() != b"exited":
                        raise Unavailable("Container did not finish.")
                    return code == 0 and bytes(output) == PASSED
            except subprocess.TimeoutExpired:
                return False
            finally:
                if proc.poll() is None:
                    proc.kill()
    except OSError as exc:
        raise Unavailable("Docker could not start the container.") from exc


def grade(program, runtime="runc"):
    name = "lms-grade-" + uuid.uuid4().hex
    created = False
    try:
        result = control(create_command(name, runtime))
        if result.returncode != 0:
            raise Unavailable("Docker could not create the grading container.")
        created = True
        with tempfile.TemporaryFile() as source:
            source.write(program.encode("utf-8"))
            source.seek(0)
            return capture(name, source)
    finally:
        # Always attempt cleanup, including on a timed-out create/start.
        cleanup = control(["docker", "rm", "-f", name])
        if created and cleanup.returncode != 0:
            raise Unavailable("Container cleanup failed; inspect the worker.")


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def reply(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/grade":
            self.reply(404, {"error": "Not found"})
            return
        expected = "Bearer " + self.server.token
        if not hmac.compare_digest(self.headers.get("Authorization", "").encode("utf-8"),
                                   expected.encode("utf-8")):
            self.reply(401, {"error": "Unauthorized"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_REQUEST:
                raise ValueError()
            data = json.loads(self.rfile.read(length))
            program = data["program"]
            if not isinstance(program, str) or not program.strip():
                raise ValueError()
        except (ValueError, KeyError, TypeError, OSError):
            self.reply(400, {"error": "Invalid request"})
            return
        try:
            passed = grade(program, self.server.runtime)
        except Unavailable:
            self.reply(503, {"error": "Grader unavailable"})
            return
        self.reply(200, {"passed": passed})

    def log_message(self, format, *args):
        # Do not log submission bodies, tests, or authorization headers.
        super().log_message(format, *args)


def main():
    token = os.environ.get("LMS_GRADER_TOKEN", "")
    if len(token) < 32:
        raise SystemExit("Set LMS_GRADER_TOKEN to a random secret of at least 32 characters.")
    runtime = os.environ.get("LMS_GRADER_RUNTIME", "runc")
    if runtime not in ("runc", "runsc"):
        raise SystemExit("LMS_GRADER_RUNTIME must be runc or runsc.")
    if control(["docker", "image", "inspect", IMAGE]).returncode:
        raise SystemExit("Docker/image not ready. Run: sh Grader/dev.sh setup")
    runtimes = control(["docker", "info", "--format", "{{json .Runtimes}}"])
    try:
        available_runtimes = json.loads(runtimes.stdout)
    except (ValueError, UnicodeDecodeError):
        available_runtimes = {}
    if runtimes.returncode != 0 or runtime not in (available_runtimes or {}):
        raise SystemExit("Configured Docker runtime unavailable: " + runtime)
    # Single worker, bounded backlog, loopback only. Development, not public hosting.
    server = HTTPServer(("127.0.0.1", 8765), Handler)
    server.token = token
    server.runtime = runtime
    print("LMS grader listening on http://127.0.0.1:8765 (" + runtime + ")", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
