"""Joke Generator Agent - Random joke generation from external APIs."""

from typing import Optional, Dict, Any
from core.agent import Agent, AgentConfig
from core.memory import ConversationMemory
from core.tools import Tool
import logging

logger = logging.getLogger(__name__)


class JokeAPITool(Tool):
    """Tool to fetch jokes from JokeAPI."""
    
    def __init__(self):
        super().__init__(
            name="joke_api",
            description="Fetches random jokes from JokeAPI"
        )
    
    def __call__(self, category: str = "any", safe_mode: bool = True) -> Dict[str, Any]:
        """Fetch a joke from JokeAPI.
        
        Args:
            category: Any, Programming, Misc, Pun, Spooky or Christmas
            safe_mode: Whether to filter explicit content
        
        Returns:
            Dictionary containing the joke
        """
        try:
            import requests
            
            # JokeAPI endpoint
            url = "https://v2.jokeapi.dev/joke/{}".format(category)
            
            # safe-mode is a flag: JokeAPI turns it on whenever it is present.
            params = {"safe-mode": ""} if safe_mode else {}
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("error"):
                return {
                    "error": True,
                    "message": "Could not fetch joke",
                }
            
            return {
                "error": False,
                "type": data.get("type"),  # "single" or "twopart"
                "setup": data.get("setup"),
                "delivery": data.get("delivery"),
                "joke": data.get("joke"),
                "category": data.get("category"),
                "flags": data.get("flags"),
            }
        except ImportError:
            return {
                "error": True,
                "message": "requests library required. Install with: pip install requests"
            }
        except Exception as e:
            logger.error(f"Error fetching joke: {e}")
            return {
                "error": True,
                "message": f"Error: {str(e)}"
            }


class ProgrammingJokesTool(Tool):
    """Tool to fetch programming-specific jokes."""
    
    def __init__(self):
        super().__init__(
            name="programming_jokes",
            description="Fetches programming-related jokes"
        )
    
    def __call__(self) -> Dict[str, Any]:
        """Fetch a programming joke."""
        try:
            import requests
            
            url = "https://v2.jokeapi.dev/joke/Programming?safe-mode"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            return data
        except Exception as e:
            logger.error(f"Error fetching programming joke: {e}")
            return {"error": True, "message": str(e)}


class KnockKnockJokesTool(Tool):
    """Tool to fetch knock-knock jokes."""
    
    def __init__(self):
        super().__init__(
            name="knock_knock_jokes",
            description="Fetches knock-knock jokes"
        )
    
    def __call__(self) -> Dict[str, Any]:
        """Fetch a knock-knock joke."""
        try:
            import requests
            
            # JokeAPI has no knock-knock category, so search the joke text instead.
            url = "https://v2.jokeapi.dev/joke/Any?safe-mode&contains=knock"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            return data
        except Exception as e:
            logger.error(f"Error fetching knock-knock joke: {e}")
            return {"error": True, "message": str(e)}


class JokeFormatterTool(Tool):
    """Tool to format jokes nicely."""
    
    def __init__(self):
        super().__init__(
            name="format_joke",
            description="Formats jokes for better presentation"
        )
    
    def __call__(self, joke_data: Dict[str, Any]) -> str:
        """Format joke data into a readable string."""
        if joke_data.get("error"):
            return f"Error: {joke_data.get('message')}"
        
        if joke_data.get("type") == "single":
            return f"😂 {joke_data.get('joke')}"
        elif joke_data.get("type") == "twopart":
            return f"😂 Setup: {joke_data.get('setup')}\n\n🎭 Punchline: {joke_data.get('delivery')}"
        else:
            return "Unknown joke format"


class JokeGenerator(Agent):
    """Agent for generating random jokes."""
    
    def __init__(self):
        config = AgentConfig(
            name="JokeGenerator",
            description="Generates random jokes from external APIs",
            max_iterations=5,
        )
        super().__init__(
            config=config,
            tools=[
                JokeAPITool(),
                ProgrammingJokesTool(),
                KnockKnockJokesTool(),
                JokeFormatterTool(),
            ],
            memory=ConversationMemory(),
        )
    
    def run(self, task: str, **kwargs) -> str:
        """Execute a joke generation task.
        
        Args:
            task: The joke request (e.g., "Tell me a programming joke")
            **kwargs: Optional parameters like category, safe_mode
        
        Returns:
            A formatted joke string
        """
        self.memory.add_message("user", task)
        
        # Determine the category based on the task
        category = kwargs.get("category", "any")
        safe_mode = kwargs.get("safe_mode", True)
        
        if "programming" in task.lower():
            category = "Programming"
        elif "miscellaneous" in task.lower():
            category = "Misc"
        
        # Get the joke
        if "knock-knock" in task.lower() or "knock knock" in task.lower():
            category = "knock-knock"
            joke_data = self.tools[2]()  # KnockKnockJokesTool
        else:
            joke_data = self.tools[0](category=category, safe_mode=safe_mode)  # JokeAPITool
        
        # Format the joke
        formatter_tool = self.tools[3]  # JokeFormatterTool
        formatted_joke = formatter_tool(joke_data)
        
        response = formatted_joke
        self.memory.add_message("assistant", response)
        
        self.execution_history.append({
            "task": task,
            "category": category,
            "response": response,
        })
        
        return response
    
    def think(self, context: str) -> str:
        """Reason about a joke request."""
        return f"Thinking about a joke for: {context}..."
    
    def get_programming_joke(self) -> str:
        """Get a programming-specific joke."""
        self.memory.add_message("user", "Tell me a programming joke")
        
        tool = self.tools[1]  # ProgrammingJokesTool
        joke_data = tool()
        
        formatter_tool = self.tools[3]
        formatted_joke = formatter_tool(joke_data)
        
        self.memory.add_message("assistant", formatted_joke)
        return formatted_joke
    
    def get_knock_knock_joke(self) -> str:
        """Get a knock-knock joke."""
        self.memory.add_message("user", "Tell me a knock-knock joke")
        
        tool = self.tools[2]  # KnockKnockJokesTool
        joke_data = tool()
        
        formatter_tool = self.tools[3]
        formatted_joke = formatter_tool(joke_data)
        
        self.memory.add_message("assistant", formatted_joke)
        return formatted_joke
    
    def get_random_joke(self, category: str = "any") -> str:
        """Get a random joke from any category."""
        self.memory.add_message("user", f"Tell me a random {category} joke")
        
        tool = self.tools[0]  # JokeAPITool
        joke_data = tool(category=category)
        
        formatter_tool = self.tools[3]
        formatted_joke = formatter_tool(joke_data)
        
        self.memory.add_message("assistant", formatted_joke)
        return formatted_joke
    
    def get_joke_history(self) -> str:
        """Get history of jokes told."""
        history = self.memory.get_history()
        return f"Total interactions: {len(history)}\nJokes generated: {len(self.execution_history)}"


if __name__ == "__main__":
    print(JokeGenerator().run("Tell me a programming joke"))
