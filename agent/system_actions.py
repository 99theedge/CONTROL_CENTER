import subprocess
from pathlib import Path
from typing import Dict, Any, Optional

DEFAULT_PROJECT_ROOT = Path(__file__).resolve().parents[3]

def _run_cmd(cmd_list, cwd: Optional[str] = None, timeout: int = 30) -> Dict[str, Any]:
    try:
        p = subprocess.run(
            cmd_list,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
        )
        return {
            "ok": p.returncode == 0,
            "rc": p.returncode,
            "stdout": p.stdout.strip(),
            "stderr": p.stderr.strip(),
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "rc": -1, "stdout": "", "stderr": "TimeoutExpired"}
    except FileNotFoundError as e:
        return {"ok": False, "rc": -2, "stdout": "", "stderr": f"command not found: {e}"}
    except Exception as e:
        return {"ok": False, "rc": -3, "stdout": "", "stderr": str(e)}

def _find_git_root(start: Optional[Path] = None) -> Optional[str]:
    start = Path(start) if start else DEFAULT_PROJECT_ROOT
    res = _run_cmd(["git", "rev-parse", "--show-toplevel"], cwd=str(start))
    if res["ok"] and res["stdout"]:
        return res["stdout"]
    return None

def _git_cwd() -> Optional[str]:
    root = _find_git_root(Path.cwd())
    if root:
        return root
    
    root2 = _find_git_root(DEFAULT_PROJECT_ROOT)
    if root2:
        return root2

    return None

def git_status() -> Dict[str, Any]:
    cwd = _git_cwd()
    if not cwd:
        return {"ok": False, "rc": -10, "stdout": "", "stderr": "Not inside a git repository"}
    return _run_cmd(["git", "status", "--short"], cwd=cwd)

def git_log(n: int = 10) -> Dict[str, Any]:
    cwd = _git_cwd()
    if not cwd:
        return {"ok": False, "rc": -10, "stdout": "", "stderr": "Not inside a git repository"}
    return _run_cmd(["git", "log", f"-{n}", "--oneline"], cwd=cwd)

def git_add_and_commit(message: str = "update from Jarvis") -> Dict[str, Any]:
    cwd = _git_cwd()
    if not cwd:
        return {"ok": False, "rc": -10, "stdout": "", "stderr": "Not inside a git repository"}

    r1 = _run_cmd(["git", "add", "."], cwd=cwd)
    if not r1["ok"]:
        return r1

    r2 = _run_cmd(["git", "commit", "-m", message], cwd=cwd)
    return {
        "status": "ok" if r2["ok"] else "error",
        "details": r2
    }

def git_push(remote: str = "origin", branch: str = "main") -> Dict[str, Any]:
    cwd = _git_cwd()
    if not cwd:
        return {"ok": False, "rc": -10, "stdout": "", "stderr": "Not inside a git repository"}

    r_remote = _run_cmd(["git", "remote", "-v"], cwd=cwd)
    if not r_remote["ok"]:
        return r_remote

    return _run_cmd(["git", "push", remote, branch], cwd=cwd, timeout=120)
