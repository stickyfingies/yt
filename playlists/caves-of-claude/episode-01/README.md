# Caves of Claude, episode 1

Claude Opus 5.6 creates a Caves of Qud character in its own image, then plays through "What's Eating the Watervine?".

![Thumbnail](thumbnail.png)

## Making the video

- [video-plan.md](video-plan.md): the first plan, with a beat sheet and draft 1 of the script
- [script.md](script.md): draft 2 of the voiceover script, the one the recording follows
- [build/build.py](build/build.py): the edit itself, from shot list to final render
- [build/thumb/thumb.py](build/thumb/thumb.py): draws the thumbnail
- [build/tts/say.py](build/tts/say.py): generates the AI voice that reads Claude's lines

The build scripts are here for reference and won't run from this repo alone. The screen recording, voiceover, soundtrack, game trailer, images and voice model are not included, and `build.py` expects them at the paths I used.

## Transcripts

- [playthrough-log.txt](transcripts/playthrough-log.txt): spoken prompts, Opensky's panel text and the in-game log, merged by time. It was machine-read from the screen recording, so expect typos and gaps. The original Claude session was not saved.
- [editing-session.md](transcripts/editing-session.md): the Claude Code session that produced the log, video plan, edit, render and thumbnail.

The editing transcript has personal details, screenshots, automatic session summaries and off-topic steps removed, and long tool inputs and outputs trimmed.
