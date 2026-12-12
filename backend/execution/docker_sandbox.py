"""
AI Money Machine OS (AMMOS) v2 - Ephemeral Sandboxed Docker Runner
Executes generated/untrusted code inside resource-capped, non-root, read-only Docker containers
with CPU, RAM, network, and execution timeout constraints.
"""

import ast
from typing import Dict, Any, List, Optional, Tuple
import os
import sys
import subprocess
import tempfile
import structlog

from backend.config import settings
from backend.constants import Environment

logger = structlog.get_logger("ammos.execution.docker_sandbox")


class DockerSandboxRunner:
    """Ephemeral Docker Container Execution Engine enforcing strict security constraints."""

    FORBIDDEN_COMMANDS = [
        "rmdir /s", "format", "rm -rf /", "shutil.rmtree('/')", "os.system('rm", "docker.sock", "/var/run/docker.sock"
    ]
    FORBIDDEN_AST_MODULES = {"ctypes", "socket", "subprocess", "pty", "resource", "winreg"}
    FORBIDDEN_AST_ATTRS = {"system", "popen", "spawnl", "execv", "rmtree", "Popen"}

    def __init__(
        self,
        runtime_image: str = "python:3.11-slim",
        memory_limit: str = "512m",
        cpu_limit: str = "1.0",
        timeout_seconds: int = 15,
        network_mode: str = "none",
        user: str = "1000:1000",
        read_only_root: bool = True,
        allow_host_fallback: Optional[bool] = None,
    ):
        self.runtime_image = runtime_image
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        self.timeout_seconds = timeout_seconds
        self.network_mode = network_mode
        self.user = user
        self.read_only_root = read_only_root
        self.allow_host_fallback = allow_host_fallback
        self._cached_docker_status: Optional[bool] = None

    def _host_fallback_permitted(self) -> bool:
        """Host subprocess execution is forbidden unless explicitly enabled outside production."""
        if settings.ENVIRONMENT == Environment.PRODUCTION:
            return False
        if self.allow_host_fallback is not None:
            return self.allow_host_fallback
        return settings.ALLOW_UNSAFE_HOST_SANDBOX_FALLBACK

    def validate_code_safety(self, code: str) -> Optional[str]:
        """Static string and AST validation before running untrusted code."""
        for forbidden in self.FORBIDDEN_COMMANDS:
            if forbidden in code:
                return f"Security Restriction: Forbidden command or Docker socket access '{forbidden}' blocked."
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.split(".")[0] in self.FORBIDDEN_AST_MODULES:
                            return f"Security Restriction: Forbidden module import '{alias.name}' blocked."
                elif isinstance(node, ast.ImportFrom) and node.module:
                    if node.module.split(".")[0] in self.FORBIDDEN_AST_MODULES:
                        return f"Security Restriction: Forbidden module import '{node.module}' blocked."
                elif isinstance(node, ast.Attribute) and node.attr in self.FORBIDDEN_AST_ATTRS:
                    return f"Security Restriction: Forbidden call attribute '{node.attr}' blocked."
        except SyntaxError:
            pass
        return None

    def is_docker_available(self) -> bool:
        """Check if Docker CLI and Docker Daemon are available and responding."""
        if self._cached_docker_status is not None:
            return self._cached_docker_status
        try:
            res = subprocess.run(["docker", "ps"], capture_output=True, text=True, timeout=2.0)
            self._cached_docker_status = (res.returncode == 0)
        except Exception:
            self._cached_docker_status = False
        return self._cached_docker_status


    def build_docker_command(self, host_script_dir: str, script_name: str = "sandboxed_script.py") -> List[str]:
        """
        Build the exact Docker CLI execution command vector.
        Enforces CPU, Memory, Network isolation, Non-Root user, Read-Only root filesystem, and tmpfs.
        """
        abs_host_dir = os.path.abspath(host_script_dir)
        cmd = [
            "docker", "run", "--rm",
            f"--cpus={self.cpu_limit}",
            f"--memory={self.memory_limit}",
            f"--network={self.network_mode}",
            "--security-opt=no-new-privileges:true",
            f"--user={self.user}"
        ]

        if self.read_only_root:
            cmd.extend(["--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m"])

        cmd.extend([
            "-v", f"{abs_host_dir}:/app:ro",
            "-w", "/app",
            self.runtime_image,
            "python", f"/app/{script_name}"
        ])

        return cmd

    def execute_code(self, code: str) -> Dict[str, Any]:
        """
        Execute untrusted code inside an ephemeral Docker container.
        Fails closed when Docker daemon is unreachable unless host fallback is explicitly enabled in non-prod.
        """
        # 1. Security Check for forbidden shell / AST / socket commands
        violation = self.validate_code_safety(code)
        if violation:
            logger.warning("Blocked forbidden OS/AST command in sandbox request", reason=violation)
            return {
                "success": False,
                "stdout": "",
                "stderr": violation,
                "exit_code": 126,
                "timed_out": False,
                "execution_mode": "BLOCKED_SECURITY"
            }

        with tempfile.TemporaryDirectory() as tmp_dir:
            script_path = os.path.join(tmp_dir, "sandboxed_script.py")
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(code)
            try:
                # Allow non-root container UID (e.g. 1000:1000) to traverse /app:ro and read script on Linux
                os.chmod(tmp_dir, 0o755)
                os.chmod(script_path, 0o644)
            except OSError:
                pass

            # 2. Check if live Docker Daemon is available
            if self.is_docker_available():
                docker_cmd = self.build_docker_command(tmp_dir, "sandboxed_script.py")
                logger.info("Executing script inside isolated Docker container", image=self.runtime_image)
                try:
                    proc = subprocess.run(
                        docker_cmd,
                        capture_output=True,
                        text=True,
                        timeout=self.timeout_seconds
                    )
                    return {
                        "success": (proc.returncode == 0),
                        "stdout": proc.stdout,
                        "stderr": proc.stderr,
                        "exit_code": proc.returncode,
                        "timed_out": False,
                        "execution_mode": "DOCKER_CONTAINER"
                    }
                except subprocess.TimeoutExpired:
                    logger.warning("Docker container execution timed out", timeout=self.timeout_seconds)
                    return {
                        "success": False,
                        "stdout": "",
                        "stderr": f"Execution Timed Out after {self.timeout_seconds} seconds in Docker sandbox.",
                        "exit_code": 124,
                        "timed_out": True,
                        "execution_mode": "DOCKER_CONTAINER"
                    }
                except Exception as exc:
                    logger.error("Docker container execution error", error=str(exc))
                    return {
                        "success": False,
                        "stdout": "",
                        "stderr": f"Docker container error: {str(exc)}",
                        "exit_code": 1,
                        "timed_out": False,
                        "execution_mode": "DOCKER_CONTAINER_ERROR"
                    }

            # 3. Fail closed by default when Docker Daemon is offline
            if not self._host_fallback_permitted():
                logger.warning("Docker Daemon unavailable and host sandbox fallback is disabled")
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": "Docker sandbox daemon is unavailable and unsafe host fallback is disabled.",
                    "exit_code": 125,
                    "timed_out": False,
                    "execution_mode": "DOCKER_UNAVAILABLE"
                }

            logger.info("Executing script via explicitly permitted dev host fallback")
            try:
                proc = subprocess.run(
                    [sys.executable, script_path],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_seconds
                )
                return {
                    "success": (proc.returncode == 0),
                    "stdout": proc.stdout,
                    "stderr": proc.stderr,
                    "exit_code": proc.returncode,
                    "timed_out": False,
                    "execution_mode": "HOST_FALLBACK (Dev Only)"
                }
            except subprocess.TimeoutExpired:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": f"Execution Timed Out after {self.timeout_seconds} seconds in fallback sandbox.",
                    "exit_code": 124,
                    "timed_out": True,
                    "execution_mode": "HOST_FALLBACK (Dev Only)"
                }
            except Exception as exc:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": f"Fallback sandbox error: {str(exc)}",
                    "exit_code": 1,
                    "timed_out": False,
                    "execution_mode": "HOST_FALLBACK (Dev Only)"
                }


# Global Default Docker Runner Singleton (fails closed unless configured for dev fallback)
docker_sandbox_runner = DockerSandboxRunner()
