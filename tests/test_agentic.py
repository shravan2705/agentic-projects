"""Run with: python -m unittest discover -s tests"""
import importlib
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import AgentTeam, ConversationMemory, Planner, Tool, ToolRegistry
from examples.basic_agent import CalculatorTool
from use_cases.joke_generator import JokeFormatterTool, JokeGenerator


class Greet(Tool):
    def __init__(self):
        super().__init__("greet", "Greets someone")

    def __call__(self, name: str) -> str:
        return f"Hello, {name}"


class CoreTest(unittest.TestCase):
    def test_tool_registry_runs_tools_and_rejects_unknown_ones(self):
        registry = ToolRegistry()
        registry.register(Greet())
        self.assertEqual(registry.execute("greet", name="Sam"), "Hello, Sam")
        self.assertTrue(registry.get_schemas()[0].parameters["name"]["required"])
        with self.assertRaises(ValueError):
            registry.execute("missing")

    def test_planner_walks_through_steps_in_order(self):
        planner = Planner()
        plan = planner.create_plan("ship", ["build", "test"])
        self.assertEqual(planner.get_next_step(plan.id).description, "build")
        for step in plan.steps:
            planner.execute_step(plan.id, step.id, "done")
        self.assertTrue(planner.is_plan_complete(plan.id))

    def test_conversation_memory_keeps_the_newest_messages(self):
        memory = ConversationMemory(max_size=2)
        for text in "abc":
            memory.add_message("user", text)
        self.assertEqual(memory.get_context(), "USER: b\nUSER: c\n")


class ExamplesTest(unittest.TestCase):
    def test_documented_examples_run(self):
        for name, expected in [("basic_agent", "10 + 5 = 15"), ("multi_agent_system", "'agent_count': 2")]:
            run = subprocess.run([sys.executable, "-m", f"examples.{name}"], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn(expected, run.stdout)

    def test_calculator_refuses_code(self):
        self.assertEqual(CalculatorTool()("2 + 3 * 4"), 14)
        self.assertIn("Error", CalculatorTool()("__import__('os').getcwd()"))

    def test_every_use_case_runs_in_a_team(self):
        classes = [("research_agent", "ResearchAgent"), ("code_assistant", "CodeAssistant"),
                   ("data_analyst", "DataAnalyst"), ("customer_support", "SupportAgent"),
                   ("content_creator", "ContentCreator")]
        agents = [getattr(importlib.import_module(f"use_cases.{m}"), c)() for m, c in classes]
        results = AgentTeam(agents).collaborate("a task")
        self.assertEqual(len(results), 5)
        self.assertFalse([r for r in results.values() if r.startswith("Error")])


class JokeTest(unittest.TestCase):
    def test_formats_both_joke_types_and_errors(self):
        fmt = JokeFormatterTool()
        self.assertIn("ha", fmt({"type": "single", "joke": "ha"}))
        self.assertIn("Punchline: b", fmt({"type": "twopart", "setup": "a", "delivery": "b"}))
        self.assertEqual(fmt({"error": True, "message": "offline"}), "Error: offline")

    def test_request_picks_the_right_tool(self):
        agent = JokeGenerator()
        agent.tools[0] = lambda category, safe_mode: {"type": "single", "joke": f"api:{category}"}
        agent.tools[2] = lambda: {"type": "single", "joke": "knock"}
        self.assertIn("api:Programming", agent.run("Tell me a programming joke"))
        self.assertIn("knock", agent.run("Tell me a knock-knock joke"))


class ClaudeClientTest(unittest.TestCase):
    def test_request_and_reply(self):
        """Checks the request against a fake server, so no API call is made."""
        try:
            import anthropic
        except ImportError:
            self.skipTest("anthropic not installed")
        from http.server import BaseHTTPRequestHandler, HTTPServer
        from threading import Thread
        from unittest.mock import patch
        from llm import AnthropicChat, Message
        sent = []

        class Fake(BaseHTTPRequestHandler):
            def do_POST(self):
                sent.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                body = json.dumps({"id": "m", "type": "message", "role": "assistant", "model": "claude-opus-5-6",
                                   "stop_reason": "end_turn", "stop_sequence": None,
                                   "content": [{"type": "thinking", "thinking": "", "signature": "s"},
                                               {"type": "text", "text": "Hi"}],
                                   "usage": {"input_tokens": 3, "output_tokens": 1}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Fake)
        Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        with patch.dict(os.environ, {"ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}"}):
            reply = AnthropicChat(api_key="test").generate(
                [Message(role="system", content="Be brief."), Message(role="user", content="Hello")])
        self.assertEqual(reply.content, "Hi")
        self.assertEqual(sent[0]["system"], "Be brief.")
        self.assertEqual([m["role"] for m in sent[0]["messages"]], ["user"])
        self.assertNotIn("temperature", sent[0])


if __name__ == "__main__":
    unittest.main()
