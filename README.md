# agentic-projects: the building blocks of an AI agent

[![ci](https://github.com/shravan2705/agentic-projects/actions/workflows/ci.yml/badge.svg)](https://github.com/shravan2705/agentic-projects/actions/workflows/ci.yml)

Small Python classes that show how an agent is put together: **tools, memory, a planner and a team of agents**.
Read them, run the examples, then build your own agent on top.

> **This is a learning skeleton, not a production framework.** The examples run offline without a model.
> Most use cases return placeholder text that shows where your own logic goes. The table below says which.

## Quick start

You need Python 3.10 or newer.

```bash
git clone https://github.com/shravan2705/agentic-projects
cd agentic-projects

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m examples.basic_agent           # one agent with a calculator tool
python -m examples.multi_agent_system    # two agents working on the same task
python -m unittest discover -s tests     # 9 tests
```

On Windows, activate with `.venv\Scripts\activate`. Run the commands from the repository folder.

Real output of `python -m examples.basic_agent`:

```text
Task: What is 10 + 5?
Result: 10 + 5 = 15

Task: Calculate 20 * 3
Result: 20 * 3 = 60

Task: Solve 100 / 4
Result: 100 / 4 = 25.0

Agent Status:
{'name': 'BasicAgent', 'status': 'ready', 'tools_count': 1, 'iterations': 3}
```

## Build your first agent

Save this as `my_agent.py` in the repository folder and run `python my_agent.py`:

```python
from core import Agent, AgentConfig, ConversationMemory, Tool


class GreetingTool(Tool):
    def __init__(self):
        super().__init__(name="greet", description="Greets someone by name")

    def __call__(self, name: str) -> str:
        return f"Hello, {name}!"


class GreetingAgent(Agent):
    def think(self, context: str) -> str:
        return f"I should greet {context}"

    def run(self, task: str, **kwargs) -> str:
        self.memory.add_message("user", task)
        reply = self.tools[0](task)
        self.memory.add_message("assistant", reply)
        return reply


agent = GreetingAgent(AgentConfig(name="Greeter"), tools=[GreetingTool()], memory=ConversationMemory())
print(agent.run("Sam"))             # Hello, Sam!
print(agent.memory.get_context())   # the conversation so far
```

## What's inside

| Part | File | What it does |
|---|---|---|
| **Agent** | `core/agent.py` | Base class: you write `run()` and `think()` |
| **AgentTeam** | `core/agent.py` | Gives the same task to each agent in turn and collects the results |
| **Tools** | `core/tools.py` | Tool base class, a registry, and schemas read from the function signature |
| **Memory** | `core/memory.py` | Key-value store and conversation history, kept in memory only |
| **Planner** | `core/planner.py` | Tracks a list of steps you give it. It doesn't create the steps itself |
| **Reasoner** | `core/reasoning.py` | Placeholder: returns fixed steps and a fixed confidence score |

### Use cases

| Use case | File | Status |
|---|---|---|
| Joke generator | `use_cases/joke_generator.py` | **Works:** fetches jokes from the public [JokeAPI](https://jokeapi.dev/) |
| Research, code, data, support and content agents | `use_cases/` | **Placeholders:** the tools return sample values for you to replace |

```bash
pip install requests
python -m use_cases.joke_generator
```

## Add a real model

`llm/` has one client for Claude and one for OpenAI, with the same `generate()` method. API calls are billed to your account.

```bash
pip install "anthropic>=0.125"
export ANTHROPIC_API_KEY=...
```

```python
from llm import AnthropicChat, Message

reply = AnthropicChat().generate([
    Message(role="system", content="Answer in one sentence."),
    Message(role="user", content="What is an AI agent?"),
])
print(reply.content)
```

For OpenAI, run `pip install "openai>=1.0.0"`, set `OPENAI_API_KEY`, and use `OpenAIChat` instead.
The Claude request is tested against a fake server. Neither client is tested against the real service, and streaming isn't implemented.

## Limits

- There is no loop in which a model chooses tools. For that, see [build-ai-agents](https://github.com/shravan2705/build-ai-agents).
- Nothing is saved to disk. For memory that survives a restart, see [memory-agent](https://github.com/shravan2705/memory-agent).
- There is no login, encryption or human approval step.

## Contributing

Turning a placeholder into something that works is the most useful contribution. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Released under the [MIT License](LICENSE).
