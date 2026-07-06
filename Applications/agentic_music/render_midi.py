"""
Turns the structured song state into a real, playable .mid file so the
demo produces a tangible artifact — not just printed JSON.
"""

from midiutil import MIDIFile

# very small chord -> MIDI note triad lookup (root position, octave 4)
CHORD_NOTES = {
    "C": [60, 64, 67],
    "Dm": [62, 65, 69],
    "Em": [64, 67, 71],
    "F": [65, 69, 72],
    "G": [67, 71, 74],
    "Am": [69, 72, 76],
    "Bdim": [71, 74, 77],
}

INSTRUMENT_PROGRAM = {
    "piano": 0,
    "bass": 33,
    "strings": 48,
    "drums": 0,  # simplified — not using a real drum channel for this demo
}

DYNAMICS_VELOCITY = {
    "soft": 55,
    "medium": 80,
    "loud": 110,
}


def render_song_to_midi(song: dict, out_path: str) -> str:
    tracks = []
    for section_name, section in song["sections"].items():
        for instrument in section["instrumentation"]:
            tracks.append((section_name, instrument))

    midi = MIDIFile(numTracks=len(tracks))
    tempo = song.get("tempo_bpm", 96)

    time_cursor_by_track = {}
    for i, (section_name, instrument) in enumerate(tracks):
        midi.addTrackName(i, 0, f"{section_name}_{instrument}")
        midi.addTempo(i, 0, tempo)
        time_cursor_by_track[i] = 0.0

    # lay out sections sequentially in time, one bar = 4 beats
    time_cursor = 0.0
    for section_name, section in song["sections"].items():
        bars = section["bars"]
        chords = section["chords"]
        velocity = DYNAMICS_VELOCITY.get(section["dynamics"], 80)

        for bar_i in range(bars):
            chord_name = chords[bar_i % len(chords)]
            notes = CHORD_NOTES.get(chord_name, CHORD_NOTES["C"])
            for instrument in section["instrumentation"]:
                track_i = tracks.index((section_name, instrument))
                program = INSTRUMENT_PROGRAM.get(instrument, 0)
                midi.addProgramChange(track_i, 0, time_cursor, program)
                if instrument == "bass":
                    # just the root note, one octave down, held for the bar
                    midi.addNote(track_i, 0, notes[0] - 12, time_cursor, 4, velocity)
                else:
                    for note in notes:
                        midi.addNote(track_i, 0, note, time_cursor, 4, velocity)
            time_cursor += 4  # advance one bar (4 beats)

    with open(out_path, "wb") as f:
        midi.writeFile(f)
    return out_path
