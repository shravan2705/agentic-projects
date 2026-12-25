"""Anthropic LLM integration."""

from typing import List, Optional, Dict, Any
import os
from .base import BaseLLM, Message, LLMResponse


class AnthropicChat(BaseLLM):
    """Anthropic Claude API integration."""
    
    def __init__(self, model: str = "claude-opus-5-6", api_key: Optional[str] = None):
        self.model = model
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment")
    
    def generate(
        self,
        messages: List[Message],
        max_tokens: int = 16000,
        **kwargs,
    ) -> LLMResponse:
        """Generate a response using Anthropic API."""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.api_key)
            
            # Claude takes the system prompt as its own parameter, not as a message.
            system = "\n\n".join(m.content for m in messages if m.role == "system")
            formatted_messages = [
                {"role": m.role, "content": m.content}
                for m in messages if m.role != "system"
            ]
            if system:
                kwargs["system"] = system
            
            response = client.beta.messages.create(
                model=self.model,
                messages=formatted_messages,
                max_tokens=max_tokens,
                # If a safety check declines the request, the API retries it on a fallback model.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                **kwargs,
            )
            
            return LLMResponse(
                # The reply can also hold thinking blocks, so keep only the text.
                content="".join(b.text for b in response.content if b.type == "text"),
                model=self.model,
                stop_reason=response.stop_reason,
                usage={
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                },
            )
        except ImportError:
            raise ImportError("anthropic package required. Install with: pip install anthropic")
    
    def stream(self, messages: List[Message], **kwargs):
        """Stream a response."""
        raise NotImplementedError("Streaming not yet implemented")
