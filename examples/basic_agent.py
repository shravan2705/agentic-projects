"""Basic example of creating and using an agent."""

import ast
import operator
import re

from core.agent import Agent, AgentConfig
from core.memory import ConversationMemory
from core.tools import Tool
from core.planner import Planner

OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def calculate(node):
    """Evaluate + - * / on numbers only. Safer than eval(), which would run any code."""
    if isinstance(node, ast.Expression):
        return calculate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](calculate(node.left), calculate(node.right))
    raise ValueError("only + - * / on numbers is supported")


class CalculatorTool(Tool):
    """Simple calculator tool."""
    
    def __init__(self):
        super().__init__(
            name="calculator",
            description="Performs basic mathematical operations"
        )
    
    def __call__(self, expression: str) -> float:
        """Evaluate a mathematical expression."""
        try:
            return calculate(ast.parse(expression.strip(), mode="eval"))
        except Exception as e:
            return f"Error: {str(e)}"


class SimpleAgent(Agent):
    """A simple agent implementation."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(
            config=config,
            tools=[CalculatorTool()],
            memory=ConversationMemory(),
        )
        self.planner = Planner()
    
    def run(self, task: str, **kwargs) -> str:
        """Execute a task."""
        self.memory.add_message("user", task)
        
        # Think about the task
        thought = self.think(task)
        self.memory.add_message("assistant", thought)
        
        # Create a plan
        plan = self.planner.create_plan(
            goal=task,
            steps_description=[
                "Parse the task",
                "Execute the calculation",
                "Format the result",
            ],
        )
        
        # Execute the plan one step at a time
        match = re.search(r"\d[\d\s.+*/()-]*", task)
        expression = match.group().strip() if match else ""
        calculator = self.tools[0]
        response = f"{expression} = {calculator(expression)}" if expression else "No calculation found"
        for step, result in zip(plan.steps, [expression, response, response]):
            self.planner.execute_step(plan.id, step.id, result)
        self.memory.add_message("assistant", response)
        
        self.execution_history.append({
            "task": task,
            "response": response,
        })
        
        return response
    
    def think(self, context: str) -> str:
        """Reason about a task."""
        return f"This needs the calculator: {context}"


if __name__ == "__main__":
    # Create agent
    config = AgentConfig(
        name="BasicAgent",
        description="A basic demonstration agent",
        max_iterations=5,
    )
    
    agent = SimpleAgent(config)
    
    # Run some tasks
    tasks = [
        "What is 10 + 5?",
        "Calculate 20 * 3",
        "Solve 100 / 4",
    ]
    
    for task in tasks:
        result = agent.run(task)
        print(f"Task: {task}")
        print(f"Result: {result}\n")
    
    # Show status
    print("Agent Status:")
    print(agent.get_status())
