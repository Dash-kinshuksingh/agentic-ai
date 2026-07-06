"""
Shared 'song state' for the agentic music demo.

We represent a song as structured data (sections, chords, tempo,
instrumentation, dynamics) rather than raw audio — that keeps the demo
fast, deterministic, and inspectable, while still letting us render a
real playable MIDI file at the end so it doesn't feel like just JSON.
"""

import copy

SONG = {
    "title": "Untitled Demo Track",
    "tempo_bpm": 96,
    "key": "C major",
    "sections": {
        "intro": {
            "bars": 4,
            "chords": ["C", "G", "Am", "F"],
            "instrumentation": ["piano"],
            "dynamics": "soft",
        },
        "verse": {
            "bars": 8,
            "chords": ["C", "G", "Am", "F", "C", "G", "F", "G"],
            "instrumentation": ["piano", "bass"],
            "dynamics": "medium",
        },
        "chorus": {
            "bars": 8,
            "chords": ["F", "C", "G", "Am", "F", "C", "G", "G"],
            "instrumentation": ["piano", "bass"],
            "dynamics": "medium",
        },
    },
}


def get_song_state(_=None) -> dict:
    return copy.deepcopy(SONG)


def get_section(section_name: str) -> dict:
    section = SONG["sections"].get(section_name)
    if not section:
        return {"error": f"no section named {section_name}"}
    return copy.deepcopy(section)


def update_section(section_name: str, bars: int = None, chords: list = None,
                    instrumentation: list = None, dynamics: str = None) -> dict:
    section = SONG["sections"].get(section_name)
    if not section:
        return {"error": f"no section named {section_name}"}
    if bars is not None:
        section["bars"] = bars
    if chords is not None:
        section["chords"] = chords
    if instrumentation is not None:
        section["instrumentation"] = instrumentation
    if dynamics is not None:
        section["dynamics"] = dynamics
    return {"status": "updated", "section": section_name, "new_state": copy.deepcopy(section)}


def set_tempo(tempo_bpm: int) -> dict:
    SONG["tempo_bpm"] = tempo_bpm
    return {"status": "updated", "tempo_bpm": tempo_bpm}
