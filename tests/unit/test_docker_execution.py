"""
AI Money Machine OS (AMMOS) v2 - Sandboxed Docker Code Execution & Git Delivery Test Suite
Verifies Docker sandbox configuration, security constraints (CPU/RAM limits, non-root, read-only root, network=none),
stdout/stderr capture, exit codes, timeout enforcement, Git commit abstraction, and token credential safety.
"""

from typing import Dict, Any
import os
import tempfile
import pytest

from backend.execution.docker_sandbox import DockerSandboxRunner, docker_sandbox_runner
from backend.execution.git_delivery import GitDeliveryManager, git_delivery_manager
from backend.execution.executor import WorkBreakdownExecutor, ExecutionTask


def test_docker_command_security_flags_construction():
    """Verify Docker CLI argument vector enforces non-root, read-only, network=none, CPU & memory limits."""
    runner = DockerSandboxRunner(
        runtime_image="python:3.11-slim",
        memory_limit="512m",
        cpu_limit="1.0",
        network_mode="none",
        user="1000:1000",
        read_only_root=True
    )
    cmd = runner.build_docker_command(host_script_dir="/tmp/test_dir", script_name="sandboxed_script.py")
    cmd_str = " ".join(cmd)

    # Security Constraints Assertions
    assert "docker run --rm" in cmd_str
    assert "--cpus=1.0" in cmd_str
    assert "--memory=512m" in cmd_str
    assert "--network=none" in cmd_str
    assert "--security-opt=no-new-privileges:true" in cmd_str
    assert "--user=1000:1000" in cmd_str
    assert "--read-only" in cmd_str
    assert "--tmpfs /tmp:rw,noexec,nosuid,size=64m" in cmd_str
    assert ":/app:ro" in cmd_str  # Host directory mounted read-only
    assert "python:3.11-slim" in cmd_str
    assert "python /app/sandboxed_script.py" in cmd_str


def test_forbidden_command_and_socket_blocking():
    """Verify runner blocks dangerous host shell commands and Docker socket access."""
    runner = DockerSandboxRunner()

    # Dangerous OS command
    res1 = runner.execute_code("import os; os.system('rm -rf /')")
    assert res1["success"] is False
    assert res1["exit_code"] == 126
    assert "Security Restriction" in res1["stderr"]
    assert res1["execution_mode"] == "BLOCKED_SECURITY"

    # Docker socket access attempt
    res2 = runner.execute_code("with open('/var/run/docker.sock') as f: pass")
    assert res2["success"] is False
    assert res2["exit_code"] == 126
    assert "Security Restriction" in res2["stderr"]


def test_successful_sandbox_execution_stdout_stderr_exit_code():
    """Verify execution captures stdout, stderr, and exit code when dev host fallback is permitted."""
    runner = DockerSandboxRunner(allow_host_fallback=True)
    runner.is_docker_available = lambda: False

    # Successful Python Code
    code_ok = "import sys\nprint('HELLO_SANDBOX')\nsys.stderr.write('WARN_LOG\\n')\nsys.exit(0)"
    res_ok = runner.execute_code(code_ok)

    assert res_ok["success"] is True
    assert "HELLO_SANDBOX" in res_ok["stdout"]
    assert "WARN_LOG" in res_ok["stderr"]
    assert res_ok["exit_code"] == 0

    # Failing Python Code with exit code 5
    code_fail = "import sys\nsys.stderr.write('CRITICAL_ERROR')\nsys.exit(5)"
    res_fail = runner.execute_code(code_fail)

    assert res_fail["success"] is False
    assert res_fail["exit_code"] == 5
    assert "CRITICAL_ERROR" in res_fail["stderr"]


def test_timeout_enforcement():
    """Verify execution times out safely if script exceeds timeout_seconds limit."""
    runner = DockerSandboxRunner(timeout_seconds=0.1, allow_host_fallback=True)
    runner.is_docker_available = lambda: False
    infinite_code = "import time\ntime.sleep(2)"

    res = runner.execute_code(infinite_code)
    assert res["success"] is False
    assert res["timed_out"] is True
    assert res["exit_code"] == 124
    assert "Timed Out" in res["stderr"]



def test_docker_daemon_unavailable_fallback():
    """Verify fail-closed behavior by default and explicit dev fallback when permitted."""
    runner_strict = DockerSandboxRunner()
    runner_strict.is_docker_available = lambda: False
    res_strict = runner_strict.execute_code("print('SHOULD_FAIL_CLOSED')")
    assert res_strict["success"] is False
    assert res_strict["execution_mode"] == "DOCKER_UNAVAILABLE"

    runner_dev = DockerSandboxRunner(allow_host_fallback=True)
    runner_dev.is_docker_available = lambda: False
    res = runner_dev.execute_code("print('FALLBACK_MODE_RUN')")
    assert res["success"] is True
    assert "FALLBACK_MODE_RUN" in res["stdout"]
    assert "HOST_FALLBACK" in res["execution_mode"]


def test_git_delivery_manager_and_credential_sanitization():
    """Verify Git commit creation and token credential sanitization in URLs."""
    delivery = GitDeliveryManager()
    
    # 1. Test URL Sanitization
    raw_url = "https://ghp_abcdef123456789SecretToken@github.com/myorg/myrepo.git"
    sanitized = delivery.sanitize_url(raw_url)
    assert "ghp_abcdef123456789SecretToken" not in sanitized
    assert sanitized == "https://***@github.com/myorg/myrepo.git"

    # 2. Test Git Commit Delivery in temporary repository folder
    with tempfile.TemporaryDirectory() as tmp_repo:
        with open(os.path.join(tmp_repo, "README.md"), "w") as f:
            f.write("# Generated Deliverable Project\nBuilt by AMMOS Agent")

        git_res = delivery.commit_and_push_deliverables(
            repo_dir=tmp_repo,
            remote_url="https://ghp_secretToken123@github.com/example/deliverable.git",
            commit_message="Initial AMMOS Deliverable Build"
        )

        assert git_res["success"] is True
        assert git_res["commit_hash"] is not None
        assert "ghp_secretToken123" not in git_res["sanitized_remote_url"]
        assert git_res["sanitized_remote_url"] == "https://***@github.com/example/deliverable.git"
        assert "COMMITTED" in git_res["status"]


@pytest.mark.asyncio
async def test_work_breakdown_executor_integration():
    """Verify WorkBreakdownExecutor delegates code execution to Docker runner and supports Git delivery."""
    executor = WorkBreakdownExecutor()

    # 1. Execute task via WorkBreakdownExecutor
    task = ExecutionTask(
        task_id="task_test_001",
        name="Build Python Bot Script",
        description="Automated lead collection script",
        assigned_skill="python"
    )
    ok, artifacts, log_out = await executor.execute_task("exec_test_999", task)

    assert ok is True
    assert len(artifacts) >= 2
    assert "Executed Python Script Sandbox" in log_out

    # 2. Deliver via Git
    with tempfile.TemporaryDirectory() as deliver_dir:
        with open(os.path.join(deliver_dir, "index.html"), "w") as f:
            f.write("<h1>AMMOS Build</h1>")

        deliv_res = executor.deliver_project_via_git(deliver_dir, commit_message="Deploy Build")
        assert deliv_res["success"] is True
        assert deliv_res["commit_hash"] is not None
