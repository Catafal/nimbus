"""Run a single isolated subscription turn for an evaluation role."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

import providers

MODEL = "gpt-6-luna"
EFFORT = "medium"


def complete(instructions, schema, payload):
    if sys.platform != "darwin":
        raise RuntimeError("The isolated subscription runner requires macOS.")
    env = {k: os.environ[k] for k in ("HOME", "PATH", "TMPDIR", "USER", "LANG", "CODEX_HOME") if k in os.environ}
    with tempfile.TemporaryDirectory(prefix="nimbus-returns-") as directory:
        root = Path(directory)
        work = root / "work"
        work.mkdir()
        catalog, shape, output = (root / n for n in ("catalog.json", "schema.json", "reply.txt"))
        entry = dict(providers.CODEX_CATALOG["models"][0], slug=MODEL, base_instructions=instructions,
                     default_reasoning_level=EFFORT,
                     supported_reasoning_levels=[{"effort": EFFORT, "description": "Medium"}])
        catalog.write_text(json.dumps({"models": [entry]}))
        shape.write_text(json.dumps(schema))
        args = ["/usr/bin/sandbox-exec", "-p", providers.CODEX_PROFILE,
                "-D", f"USER_DIR={Path.home().resolve()}",
                "-D", f"CODEX_DIR={Path(env.get('CODEX_HOME', Path.home() / '.codex')).resolve()}",
                "codex", "exec", "-m", MODEL, "--sandbox", "read-only", "--ephemeral", "--ignore-user-config",
                "--ignore-rules", "--skip-git-repo-check", "-c", 'forced_login_method="chatgpt"',
                "-c", f"model_catalog_json={json.dumps(str(catalog))}", "-c", f'model_reasoning_effort="{EFFORT}"',
                "-c", 'web_search="disabled"', "-c", "project_doc_max_bytes=0",
                "-c", "skills.include_instructions=false", "-c", 'approval_policy="never"',
                "-c", "tools.update_plan.enabled=false", "-c", "tools.experimental_request_user_input.enabled=false"]
        for feature in providers.CODEX_DISABLED:
            args.extend(["--disable", feature])
        args.extend(["--output-schema", str(shape), "--output-last-message", str(output), "-"])
        try:
            proc = subprocess.run(args, cwd=work, env=env, input=instructions + "\n" + payload,
                                  capture_output=True, text=True, timeout=90)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise RuntimeError("Subscription turn could not complete.") from exc
        if proc.returncode or not output.is_file():
            raise RuntimeError(f"Subscription turn failed (exit {proc.returncode}).")
        return output.read_text()


def seller_extract(provider, message, context):
    # Keep production's serialization, prompt, schema and validation. Each visit runs in its own process.
    def transport(payload):
        return complete(providers.INSTRUCTIONS, providers.SCHEMA, payload)
    with patch.object(providers, "_codex", transport):
        return providers.extract(provider, message, context)
