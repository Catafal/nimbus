import io
import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import providers


RIDER = {"use": "touring", "experience": "novice", "budget": 55, "decline": False, "clear": [], "questions": [], "about": []}


def response(body):
    return io.BytesIO(json.dumps(body).encode())


class ProviderTests(unittest.TestCase):
    def test_api_sends_the_selected_model_and_extracts_a_message(self):
        message = {"type": "output_text", "text": json.dumps(RIDER)}
        body = {"status": "completed", "output": [
            {"type": "reasoning"}, {"type": "message", "content": [message]},
        ]}
        env = {"OPENAI_API_KEY": "fixture", "OPENAI_MODEL": "selected-model"}
        with patch.dict(os.environ, env, clear=True), patch(
            "providers.request.urlopen", return_value=response(body)
        ) as send:
            self.assertEqual(providers.extract("openai", "riding", "clerk question"), RIDER)
        request = send.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.openai.com/v1/responses")
        self.assertEqual(request.get_header("Authorization"), "Bearer fixture")
        payload = json.loads(request.data)
        self.assertEqual(payload["model"], "selected-model")
        self.assertEqual(payload["tools"], [])
        self.assertTrue(payload["text"]["format"]["strict"])
        self.assertEqual(json.loads(payload["input"]), {
            "clerk_context": "clerk question", "rider_message": "riding",
        })

    def test_missing_api_key_never_switches_to_codex(self):
        with patch.dict(os.environ, {}, clear=True), patch("providers.subprocess.run") as run:
            with self.assertRaisesRegex(RuntimeError, "OPENAI_API_KEY"):
                providers.extract("openai", "hello", "")
            run.assert_not_called()

    def test_api_errors_only_report_status(self):
        error = HTTPError("https://example.invalid", 401, "private detail", {}, None)
        with patch.dict(os.environ, {"OPENAI_API_KEY": "fixture"}), patch(
            "providers.request.urlopen", side_effect=error
        ):
            with self.assertRaisesRegex(RuntimeError, "HTTP 401") as caught:
                providers.extract("openai", "hello", "")
            self.assertNotIn("private detail", str(caught.exception))

    def test_incomplete_or_refused_output_does_not_change_rider(self):
        refusal = {"type": "message", "content": [{"type": "refusal", "refusal": "no"}]}
        for body in ({"status": "incomplete"}, {"status": "completed", "output": [refusal]}, {}):
            with self.subTest(body=body), patch.dict(os.environ, {"OPENAI_API_KEY": "fixture"}), patch(
                "providers.request.urlopen", return_value=response(body)
            ):
                with self.assertRaisesRegex(RuntimeError, "no completed extraction"):
                    providers.extract("openai", "hello", "")

    def test_only_chatgpt_sign_in_can_launch_subscription_extraction(self):
        for status in ("Logged in using an API key", "Not logged in"):
            result = subprocess.CompletedProcess([], 0, stdout="", stderr=status)
            with self.subTest(status=status), patch("providers.sys.platform", "darwin"), patch("providers.subprocess.run", return_value=result) as run:
                with self.assertRaisesRegex(RuntimeError, "sign in with ChatGPT"):
                    providers.extract("codex", "hello", "")
                self.assertEqual(run.call_count, 1)
                self.assertEqual(run.call_args.args[0], ["codex", "login", "status"])

    def test_codex_uses_an_empty_workdir_and_excludes_keys(self):
        calls = []

        def run(args, cwd, env, **options):
            self.assertEqual(list(cwd.iterdir()), [])
            self.assertNotIn("OPENAI_API_KEY", env)
            self.assertNotIn("CODEX_API_KEY", env)
            calls.append(cwd)
            if args[1] == "login":
                return subprocess.CompletedProcess(args, 0, stdout="", stderr="Logged in using ChatGPT")
            self.assertEqual(args[0], "/usr/bin/sandbox-exec")
            self.assertEqual(args[args.index("--model") + 1], providers.CODEX_MODEL)
            catalog = next(arg for arg in args if arg.startswith("model_catalog_json="))
            catalog_path = Path(json.loads(catalog.split("=", 1)[1]))
            model = json.loads(catalog_path.read_text())["models"][0]
            self.assertEqual(model["slug"], providers.CODEX_MODEL)
            self.assertEqual(model["shell_type"], "disabled")
            self.assertEqual(model["experimental_supported_tools"], [])
            self.assertIn("--ignore-user-config", args)
            self.assertIn("--ignore-rules", args)
            self.assertIn("--ephemeral", args)
            self.assertEqual(args[args.index("--sandbox") + 1], "read-only")
            self.assertIn('forced_login_method="chatgpt"', args)
            self.assertIn('"rider_message": "latest"', options["input"])
            self.assertNotIn("latest", args)
            schema = Path(args[args.index("--output-schema") + 1])
            self.assertEqual(json.loads(schema.read_text())["required"], list(RIDER))
            Path(args[args.index("--output-last-message") + 1]).write_text(json.dumps(RIDER))
            return subprocess.CompletedProcess(args, 0)

        with patch("providers.sys.platform", "darwin"), patch.dict(os.environ, {"OPENAI_API_KEY": "fixture", "CODEX_API_KEY": "fixture"}), patch(
            "providers.subprocess.run", side_effect=run
        ):
            self.assertEqual(providers.extract("codex", "latest", ""), RIDER)
        self.assertEqual(len(calls), 2)
        self.assertFalse(calls[-1].exists())

    def test_fields_are_validated_before_the_clerk_uses_them(self):
        invalid = [{"budget": True}, {"budget": -1}, {"budget": 5.5}, {"decline": 0},
                   {"clear": ["budget"]}, {"clear": None}, {"clear": ["order"]}, {"use": "school"}, {"experience": "expert"}, {"order": True}, {"questions": ["invent"]}, {"about": "ash"}]
        for change in invalid:
            with self.subTest(change=change), patch("providers._codex", return_value=json.dumps(RIDER | change)):
                with self.assertRaisesRegex(RuntimeError, "invalid rider requirements"):
                    providers.extract("codex", "hello", "")
        for raw in ("garbage", "[]", "{}"):
            with self.subTest(raw=raw), patch("providers._codex", return_value=raw):
                with self.assertRaises(RuntimeError):
                    providers.extract("codex", "hello", "")

    def test_empty_requirements_and_zero_budget_are_distinct(self):
        for budget in (0, None):
            fields = {"use": None, "experience": None, "budget": budget, "decline": False, "clear": [], "questions": [], "about": []}
            with self.subTest(budget=budget), patch("providers._codex", return_value=json.dumps(fields)):
                self.assertEqual(providers.extract("codex", "hello", ""), fields)

    def test_rider_can_explicitly_withdraw_a_requirement(self):
        fields = RIDER | {"budget": None, "clear": ["budget"]}
        with patch("providers._codex", return_value=json.dumps(fields)):
            self.assertEqual(providers.extract("codex", "I no longer know my budget", ""), fields)

    def test_unknown_provider_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "Unknown provider"):
            providers.extract("automatic", "hello", "")
