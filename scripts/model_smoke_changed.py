"""Detect changes relevant to the AI smoke test between two Git revisions."""

import ast
import subprocess
import sys


def read_at(revision, path):
    return subprocess.run(
        ["git", "show", f"{revision}:{path}"],
        check=True, capture_output=True, text=True,
    ).stdout


def model_settings(revision):
    generator = ast.parse(read_at(revision, "scripts/daily_blog.py"))
    relevant = [
        ast.dump(node)
        for node in generator.body
        if isinstance(node, ast.FunctionDef) and node.name in {"collect", "generate", "validate"}
        or isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "MODEL" for target in node.targets)
    ]
    workflow = read_at(revision, ".github/workflows/daily-blog.yml")
    model_setup = [
        line.strip() for line in workflow.splitlines()
        if any(marker in line for marker in ("ollama pull ", "ollama.com/install", "OLLAMA_"))
    ]
    return relevant, model_setup, read_at(revision, "config/sources.json")


if __name__ == "__main__":
    before, after = sys.argv[1:]
    try:
        changed = model_settings(before) != model_settings(after)
    except subprocess.CalledProcessError:
        # A missing previous revision should not silently suppress the test.
        changed = True
    print("true" if changed else "false")
