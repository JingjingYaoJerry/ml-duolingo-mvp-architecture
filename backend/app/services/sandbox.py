"""Subprocess-based Python runner for MVP (no network; timeout-enforced)."""

from __future__ import annotations

import ast
import json
import subprocess
import sys
import tempfile
from pathlib import Path


FORBIDDEN_NAMES = {
    "open",
    "__import__",
    "eval",
    "exec",
    "compile",
    "input",
    "breakpoint",
}


def _static_check_forbidden_calls(source: str) -> str | None:
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return f"Syntax error: {e}"

    class Visitor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.error: str | None = None

        def visit_Call(self, node: ast.Call) -> None:
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_NAMES:
                self.error = f"Disallowed call: {node.func.id}"
                return
            self.generic_visit(node)

    v = Visitor()
    v.visit(tree)
    return v.error


def run_python_tests(user_code: str, assertions: list[str], timeout_seconds: float) -> tuple[bool, str, dict]:
    """
    Runs user_code in _ns, then eval(assertion, _ns, _ns) for each assertion.
    Returns (all_passed, message, details).
    """
    if err := _static_check_forbidden_calls(user_code):
        return False, err, {"phase": "static"}

    parts = [
        "import json, math\n",
        "_ns = {}\n",
        f"exec({user_code!r}, _ns, _ns)\n",
        "_results = []\n",
    ]
    for i, assertion in enumerate(assertions):
        parts.append(f"_results.append(('test_{i}', bool(eval({assertion!r}, _ns, _ns))))\n")
    parts.append("print(json.dumps(_results))\n")
    harness = "".join(parts)

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(harness)
        path = f.name

    try:
        proc = subprocess.run(
            [sys.executable, path],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            cwd=tempfile.gettempdir(),
        )
    except subprocess.TimeoutExpired:
        return False, "Execution timed out", {"timeout": True}
    finally:
        Path(path).unlink(missing_ok=True)

    if proc.returncode != 0:
        err = proc.stderr.strip() or proc.stdout.strip() or "Runtime error"
        return False, err[:2000], {"returncode": proc.returncode}

    try:
        line = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "[]"
        results = json.loads(line)
    except Exception:
        return False, "Could not parse grader output", {"stdout": proc.stdout[:500]}

    failed = [name for name, ok in results if not ok]
    if failed:
        return False, f"Failed: {', '.join(failed)}", {"results": results}
    return True, "All tests passed", {"results": results}
