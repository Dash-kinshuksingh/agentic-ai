"""
Provider-agnostic LLM client for Anthropic Claude and OpenAI GPT.

Both demo scripts use this module so they work with whichever API key
is configured in .env.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import anthropic
from openai import OpenAI

from config import Settings, get_settings


@dataclass
class ToolCall:
    """A single tool invocation requested by the model."""

    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class ChatResult:
    """Normalized response from one model turn."""

    text: str
    tool_calls: list[ToolCall]

    @property
    def needs_tools(self) -> bool:
        """Return True when the model wants to call one or more tools."""
        return len(self.tool_calls) > 0


class LLMClient:
    """Unified chat interface over Anthropic and OpenAI APIs."""

    def __init__(self, settings: Settings | None = None) -> None:
        """Initialize the client for the provider defined in settings."""
        self.settings = settings or get_settings()
        self.provider = self.settings.provider
        self.model = self.settings.model

        if self.provider == "anthropic":
            self._anthropic = anthropic.Anthropic(
                api_key=self.settings.anthropic_api_key
            )
            self._openai = None
        else:
            self._openai = OpenAI(api_key=self.settings.openai_api_key)
            self._anthropic = None

    def complete_text(self, prompt: str, *, max_tokens: int = 256) -> str:
        """
        Send a single user prompt and return the model's text response.

        Used by the simple (non-tool) agent demo.
        """
        if self.provider == "anthropic":
            response = self._anthropic.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text.strip()

        response = self._openai.chat.completions.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return (response.choices[0].message.content or "").strip()

    def chat(
        self,
        messages: list[dict[str, Any]],
        *,
        system: str | None = None,
        tools: list[dict[str, Any]] | None = None,
        max_tokens: int = 1024,
    ) -> ChatResult:
        """
        Run one agent turn: optional tools, normalized text and tool calls.

        ``messages`` uses a provider-neutral shape that this client converts
        internally. See ``append_assistant_turn`` and ``append_tool_results``.
        """
        if self.provider == "anthropic":
            return self._chat_anthropic(
                messages, system=system, tools=tools, max_tokens=max_tokens
            )
        return self._chat_openai(
            messages, system=system, tools=tools, max_tokens=max_tokens
        )

    def append_assistant_turn(
        self, messages: list[dict[str, Any]], result: ChatResult
    ) -> list[dict[str, Any]]:
        """Append the assistant message for this turn to the conversation."""
        updated = list(messages)
        if self.provider == "anthropic":
            content: list[dict[str, Any]] = []
            if result.text.strip():
                content.append({"type": "text", "text": result.text})
            for call in result.tool_calls:
                content.append({
                    "type": "tool_use",
                    "id": call.id,
                    "name": call.name,
                    "input": call.arguments,
                })
            updated.append({"role": "assistant", "content": content})
        else:
            tool_calls = [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.name,
                        "arguments": json.dumps(call.arguments),
                    },
                }
                for call in result.tool_calls
            ]
            updated.append({
                "role": "assistant",
                "content": result.text or None,
                "tool_calls": tool_calls or None,
            })
        return updated

    def append_tool_results(
        self,
        messages: list[dict[str, Any]],
        tool_calls: list[ToolCall],
        results: list[Any],
    ) -> list[dict[str, Any]]:
        """Append tool execution results as the next user/tool turn."""
        updated = list(messages)
        if self.provider == "anthropic":
            blocks = [
                {
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": json.dumps(result),
                }
                for call, result in zip(tool_calls, results, strict=True)
            ]
            updated.append({"role": "user", "content": blocks})
        else:
            for call, result in zip(tool_calls, results, strict=True):
                updated.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result),
                })
        return updated

    def _chat_anthropic(
        self,
        messages: list[dict[str, Any]],
        *,
        system: str | None,
        tools: list[dict[str, Any]] | None,
        max_tokens: int,
    ) -> ChatResult:
        """Execute one Anthropic messages API call."""
        kwargs: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "messages": messages,
        }
        if system:
            kwargs["system"] = system
        if tools:
            kwargs["tools"] = tools

        response = self._anthropic.messages.create(**kwargs)

        text_parts: list[str] = []
        tool_calls: list[ToolCall] = []
        for block in response.content:
            if block.type == "text" and block.text.strip():
                text_parts.append(block.text.strip())
            elif block.type == "tool_use":
                tool_calls.append(
                    ToolCall(id=block.id, name=block.name, arguments=block.input)
                )

        return ChatResult(text="\n".join(text_parts), tool_calls=tool_calls)

    def _chat_openai(
        self,
        messages: list[dict[str, Any]],
        *,
        system: str | None,
        tools: list[dict[str, Any]] | None,
        max_tokens: int,
    ) -> ChatResult:
        """Execute one OpenAI chat completions API call."""
        openai_messages: list[dict[str, Any]] = []
        if system:
            openai_messages.append({"role": "system", "content": system})
        openai_messages.extend(messages)

        kwargs: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "messages": openai_messages,
        }
        if tools:
            kwargs["tools"] = [_anthropic_tool_to_openai(tool) for tool in tools]

        response = self._openai.chat.completions.create(**kwargs)
        message = response.choices[0].message

        text = (message.content or "").strip()
        tool_calls: list[ToolCall] = []
        if message.tool_calls:
            for call in message.tool_calls:
                tool_calls.append(
                    ToolCall(
                        id=call.id,
                        name=call.function.name,
                        arguments=json.loads(call.function.arguments),
                    )
                )

        return ChatResult(text=text, tool_calls=tool_calls)


def _anthropic_tool_to_openai(tool: dict[str, Any]) -> dict[str, Any]:
    """Convert an Anthropic-style tool schema to OpenAI function format."""
    return {
        "type": "function",
        "function": {
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["input_schema"],
        },
    }


def create_llm_client() -> LLMClient:
    """Create an LLM client using the current .env configuration."""
    return LLMClient()
