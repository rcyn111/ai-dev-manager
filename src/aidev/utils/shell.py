"""Shell / subprocess abstraction."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ShellResult:
    success: bool
    returncode: int
    stdout: str
    stderr: str


def run(cmd: list[str], *, capture: bool = True, timeout: int = 30, cwd: Path | None = None, env: dict[str, str] | None = None) -> ShellResult:
    """Run a command and return a structured result. Never raises on non-zero exit."""
    try:
        proc = subprocess.run(
            cmd,
            capture_output=capture,
            text=True,
            timeout=timeout,
            cwd=cwd,
            env=env or os.environ,
        )
        return ShellResult(success=proc.returncode == 0, returncode=proc.returncode, stdout=proc.stdout or "", stderr=proc.stderr or "")
    except FileNotFoundError:
        return ShellResult(success=False, returncode=127, stdout="", stderr=f"command not found: {cmd[0]}")
    except subprocess.TimeoutExpired:
        return ShellResult(success=False, returncode=124, stdout="", stderr=f"timed out after {timeout}s: {' '.join(cmd)}")


def find_executable(name: str) -> Path | None:
    """Find an executable in PATH."""
    p = shutil.which(name)
    return Path(p) if p else None


def get_shell() -> str:
    """Detect the current shell (zsh, bash, fish, ...)."""
    shell_path = os.environ.get("SHELL", "/bin/sh")
    return Path(shell_path).name
