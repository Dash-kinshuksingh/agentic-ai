"""
Agentic AI real-world example — music domain

A creative brief comes in ("make the chorus punchier"). The agent:
  1. Plans what needs to change
  2. Inspects the current song state
  3. Edits the relevant section(s) via tools
  4. Re-checks its own change
  5. Finalizes — which renders a real, playable .mid file

Same Plan -> Act -> Observe -> Reflect loop as the coding example,
applied to a completely different domain, to show the pattern
generalizes (this is the "agentic music tools" slide, made runnable).

Run:
    export ANTHROPIC_API_KEY=sk-ant-...
    python agent.py
"""

import json
import os
import anthropic
from song_state import get_song_state, get_section, update_section, set_tempo, SONG
from render_midi import render_song_to_midi

MODEL = "claude-sonnet-4-6"
OUT_DIR = os.path.dirname(__file__)

CREATIVE_BRIEF = (
    "Make the chorus punchier and more energetic than the verse — it "
    "should feel like a clear lift when the chorus hits. Keep the intro "
    "and verse as they are."
)

# --- tools -----------------------------------------------------------

TOOLS = [
    {
        "name": "get_song_state",
        "description": "Get the full current song state (all sections, tempo, key).",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_section",
        "description": "Get the current state of a single section by name (intro, verse, chorus).",
        "input_schema": {
            "type": "object",
            "properties": {"section_name": {"type": "string"}},
            "required": ["section_name"],
        },
    },
    {
        "name": "update_section",
        "description": (
            "Update one section's bars, chords, instrumentation, and/or dynamics. "
            "Only include the fields you want to change. Valid chords for this demo: "
            "C, Dm, Em, F, G, Am, Bdim. Valid instruments: piano, bass, strings. "
            "Valid dynamics: soft, medium, loud."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "section_name": {"type": "string"},
                "bars": {"type": "integer"},
                "chords": {"type": "array", "items": {"type": "string"}},
                "instrumentation": {"type": "array", "items": {"type": "string"}},
                "dynamics": {"type": "string"},
            },
            "required": ["section_name"],
        },
    },
    {
        "name": "set_tempo",
        "description": "Set the song's overall tempo in BPM.",
        "input_schema": {
            "type": "object",
            "properties": {"tempo_bpm": {"type": "integer"}},
            "required": ["tempo_bpm"],
        },
    },
    {
        "name": "finalize_song",
        "description": (
            "Call this once you're satisfied with the changes. Renders the final "
            "song state to a real .mid file. This ends the session."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {"type": "string", "description": "Short summary of what you changed and why."},
            },
            "required": ["summary"],
        },
    },
]

TOOL_FUNCTIONS = {
    "get_song_state": lambda: get_song_state(),
    "get_section": lambda section_name: get_section(section_name),
    "update_section": lambda **kwargs: update_section(**kwargs),
    "set_tempo": lambda tempo_bpm: set_tempo(tempo_bpm),
}

SYSTEM_PROMPT = """You are an agentic music co-producer. You edit a song's
structure using tools based on a creative brief. Always inspect the
current state of a section with get_section before changing it, make
one deliberate change at a time, and briefly explain your reasoning in
text before or after each tool call. Only change sections the brief
asks you to change. When satisfied, call finalize_song with a summary
of what changed and why — do not call any more tools after that."""


def run_agent(max_steps: int = 10) -> None:
    client = anthropic.Anthropic()

    print("=" * 70)
    print("AGENTIC MUSIC CO-PRODUCER")
    print("=" * 70)
    print(f"Creative brief: {CREATIVE_BRIEF}\n")

    messages = [{"role": "user", "content": f"Creative brief: {CREATIVE_BRIEF}"}]

    for step in range(1, max_steps + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"[step {step}] {block.text.strip()}\n")

        finalize_call = next(
            (b for b in response.content if b.type == "tool_use" and b.name == "finalize_song"), None
        )

        if finalize_call:
            summary = finalize_call.input.get("summary", "")
            print("-" * 70)
            print(f"FINALIZING: {summary}\n")
            midi_path = os.path.join(OUT_DIR, "final_song.mid")
            render_song_to_midi(get_song_state(), midi_path)
            print(f"Rendered playable MIDI to: {midi_path}")
            print("\nFinal song state:")
            print(json.dumps(get_song_state(), indent=2))
            return

        if response.stop_reason != "tool_use":
            # model produced only text with no tool call and no finalize — keep going
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": "Please continue: inspect, edit, or finalize."})
            continue

        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            fn = TOOL_FUNCTIONS[block.name]
            result = fn(**block.input)
            print(f"[step {step}] tool call: {block.name}({block.input}) -> {result}\n")
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result),
            })
        messages.append({"role": "user", "content": tool_results})

    print("Stopped after max_steps without finalizing.")


if __name__ == "__main__":
    run_agent()
