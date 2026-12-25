"""OpenAI LLM integration."""

from typing import List, Optional, Dict, Any
import os
from .base import BaseLLM, Message, LLMResponse


class OpenAIChat(BaseLLM):
    """OpenAI Chat API integration."""
    
    def __init__(self, model: str = "gpt-4", api_key: Optional[str] = None):
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment")
    
    def generate(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 1000,
        **kwargs,
    ) -> LLMResponse:
        """Generate a response using OpenAI API."""
        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key)
            
            formatted_messages = [
                {"role": m.role, "content": m.content}
                for m in messages
            ]
            
            response = client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs,
            )
            
            return LLMResponse(
                content=response.choices[0].message.content,
                model=self.model,
                stop_reason=response.choices[0].finish_reason,
                usage={
                    "input_tokens": response.usage.prompt_tokens,
                    "output_tokens": response.usage.completion_tokens,
                },
            )
        except ImportError:
            raise ImportError("openai package required. Install with: pip install openai")
    
    def stream(self, messages: List[Message], **kwargs):
        """Stream a response."""
        raise NotImplementedError("Streaming not yet implemented")
