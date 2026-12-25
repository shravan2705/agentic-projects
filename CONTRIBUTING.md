# Contributing

Thanks for helping. Replacing a placeholder in `use_cases/` or `core/reasoning.py` with something that works is the most useful place to start.

## Set up

```bash
git clone https://github.com/YOUR_USERNAME/agentic-projects
cd agentic-projects
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests
```

## Send a change

1. Create a branch: `git checkout -b my-change`
2. Make the change and add a test for it in `tests/`.
3. Run the tests. They must pass without an API key or a network connection.
4. Update the README if you changed what something does. Only describe what the code really does.
5. Open a pull request and say what changed and why.

## Report a problem

[Open an issue](https://github.com/shravan2705/agentic-projects/issues) with the command you ran, what you expected, what happened, and your Python version.
