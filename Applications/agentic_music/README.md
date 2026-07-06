# Agentic Music Co-Producer — Live Demo (pre-built, no live-coding risk)

The same Plan -> Act -> Observe -> Reflect loop as the repo triage agent,
applied to music instead of code — this is the "agentic music tools" slide,
made runnable. A creative brief comes in, the agent inspects the song,
edits it, and renders a real, playable `.mid` file at the end.

## Setup

```bash
pip install anthropic midiutil
export ANTHROPIC_API_KEY=sk-ant-...
```

## What's in here

| File | Purpose |
|---|---|
| `song_state.py` | The "song" as structured data: sections (intro/verse/chorus), each with bars, chords, instrumentation, dynamics. Also the tool functions the agent calls to read/edit it. |
| `render_midi.py` | Converts the final song state into a real, playable `.mid` file (simple chord-triad rendering, not full production — enough to actually hear the structural change). |
| `agent.py` | The agent: tools `get_song_state`, `get_section`, `update_section`, `set_tempo`, `finalize_song`, plus the creative brief and the loop itself. |

## The creative brief (already set in `agent.py`)

> "Make the chorus punchier and more energetic than the verse — it should
> feel like a clear lift when the chorus hits. Keep the intro and verse
> as they are."

## Running it

```bash
python agent.py
```

Recommended: capture a transcript as backup before the session:

```bash
python agent.py | tee run_log.txt
```

You'll see it:
1. Inspect the current chorus and verse sections
2. Reason about what "punchier" means (likely: louder dynamics, fuller
   instrumentation, maybe a tempo lift)
3. Call `update_section` on the chorus only, leaving intro/verse untouched
4. Call `finalize_song`, which renders `final_song.mid`

Open `final_song.mid` in GarageBand, a DAW, VLC, or any MIDI player to
actually hear the before/after difference in the chorus.

## Talking points

- Same exact loop shape as the coding demo — different tools, different
  domain, same pattern. That's the point of this slide.
- Play `final_song.mid` if you have a way to play MIDI in the room — the
  "lift" into the chorus is audible, not just visible in text.
- Try changing `CREATIVE_BRIEF` in `agent.py` to something else (e.g. "make
  the whole song feel more melancholic, in a minor key") and re-running
  live — since the agent reasons from the brief rather than following a
  fixed script, it'll make different structural choices.

## Resetting between runs

`song_state.py` holds the song in memory only for the duration of one
`python agent.py` run — nothing persists to disk except `final_song.mid`,
so every run starts fresh from the same original song automatically.
