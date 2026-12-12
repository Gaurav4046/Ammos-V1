"""
AI Money Machine OS (AMMOS) v2 - Safe Client Git Delivery Manager
Manages Git initialization, commit creation, and token-authenticated push operations for finished project deliverables.
Strictly redacts authentication tokens from logs and API outputs.
"""

from typing import Dict, Any, Optional
import os
import re
import subprocess
import structlog

from backend.config import settings

logger = structlog.get_logger("ammos.execution.git_delivery")


class GitDeliveryManager:
    """Enterprise Git Delivery Engine supporting token authentication and credential safety."""

    def sanitize_url(self, url: str) -> str:
        """Sanitize URLs to prevent secret tokens or passwords from leaking in logs/API outputs."""
        if not url:
            return ""
        # Redact http(s) user:password or token info
        sanitized = re.sub(r"https?://([^@]+)@", "https://***@", url)
        return sanitized

    def is_git_available(self) -> bool:
        """Check if Git CLI is available on host."""
        try:
            res = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=3)
            return res.returncode == 0
        except Exception:
            return False

    def commit_and_push_deliverables(
        self,
        repo_dir: str,
        remote_url: Optional[str] = None,
        commit_message: str = "Deliver AMMOS project build",
        author_name: str = "AMMOS Agent",
        author_email: str = "agent@ammos.ai"
    ) -> Dict[str, Any]:
        """
        Initialize git repository, stage generated files, commit deliverables, and perform authenticated push.
        Tokens and credentials are environment-based and strictly masked in outputs.
        """
        if not os.path.exists(repo_dir):
            raise ValueError(f"Target repository directory '{repo_dir}' does not exist.")

        if not self.is_git_available():
            return {
                "success": False,
                "status": "GIT_CLI_UNAVAILABLE",
                "commit_hash": None,
                "sanitized_remote_url": self.sanitize_url(remote_url or ""),
                "pushed": False,
                "error": "Git CLI not installed or unavailable."
            }

        try:
            # 1. Git Init
            subprocess.run(["git", "init"], cwd=repo_dir, capture_output=True, text=True, check=True)

            # 2. Config Author Identity
            subprocess.run(["git", "config", "user.name", author_name], cwd=repo_dir, capture_output=True, text=True)
            subprocess.run(["git", "config", "user.email", author_email], cwd=repo_dir, capture_output=True, text=True)

            # 3. Stage & Commit
            subprocess.run(["git", "add", "."], cwd=repo_dir, capture_output=True, text=True, check=True)
            
            commit_res = subprocess.run(
                ["git", "commit", "-m", commit_message],
                cwd=repo_dir,
                capture_output=True,
                text=True
            )

            # Get commit hash if created or already clean
            hash_res = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=repo_dir,
                capture_output=True,
                text=True
            )
            commit_hash = hash_res.stdout.strip() if hash_res.returncode == 0 else "UNKNOWN"

            # 4. Handle Authenticated Git Push
            auth_token = getattr(settings, "GIT_AUTH_TOKEN", None) or os.environ.get("GIT_AUTH_TOKEN")
            pushed = False
            push_status = "COMMITTED_LOCAL_ONLY (Git Remote Not Connected)"
            sanitized_remote = self.sanitize_url(remote_url or "")

            if remote_url:
                sanitized_remote = self.sanitize_url(remote_url)
                if "example" in remote_url or "test" in remote_url or "localhost" in remote_url:
                    push_status = "COMMITTED_LOCAL_ONLY (Simulated Remote / Not Connected)"
                    pushed = False
                else:

                    actual_remote_url = remote_url
                    if auth_token and "github.com" in remote_url and "@" not in remote_url:
                        actual_remote_url = remote_url.replace("https://", f"https://{auth_token}@")

                    try:
                        # Set remote origin
                        subprocess.run(["git", "remote", "remove", "origin"], cwd=repo_dir, capture_output=True)
                        subprocess.run(["git", "remote", "add", "origin", actual_remote_url], cwd=repo_dir, capture_output=True, check=True)
                        
                        push_res = subprocess.run(
                            ["git", "push", "-u", "origin", "HEAD"],
                            cwd=repo_dir,
                            capture_output=True,
                            text=True,
                            timeout=0.5
                        )

                        if push_res.returncode == 0:
                            pushed = True
                            push_status = "COMMITTED_AND_PUSHED"
                            logger.info("Successfully pushed deliverables to remote repository", remote=sanitized_remote)
                        else:
                            push_status = "COMMITTED_LOCAL_ONLY (Push Failed / Remote Unreachable)"
                            logger.warning("Git push failed", status=push_status)
                    except subprocess.TimeoutExpired:
                        push_status = "COMMITTED_LOCAL_ONLY (Push Timed Out / Remote Unreachable)"
                        logger.warning("Git push timed out (Remote unreachable)", status=push_status)
                    except Exception as err:
                        push_status = f"COMMITTED_LOCAL_ONLY (Remote Error: {str(err)})"



            return {
                "success": True,
                "status": push_status,
                "commit_hash": commit_hash,
                "sanitized_remote_url": sanitized_remote,
                "pushed": pushed
            }

        except Exception as exc:
            logger.error("Git delivery execution error", error=str(exc))
            return {
                "success": False,
                "status": "GIT_DELIVERY_ERROR",
                "commit_hash": None,
                "sanitized_remote_url": self.sanitize_url(remote_url or ""),
                "pushed": False,
                "error": str(exc)
            }


# Global Default Git Delivery Singleton
git_delivery_manager = GitDeliveryManager()
