---
name: song
description: "Generate a song locally via the media-gen MCP (ACE-Step) on the RTX 5080."
version: 1.0.0
platforms: [windows]
metadata:
  hermes:
    tags: [music, song, ace-step, media-gen]
---
# Song generation (local)
Use the media-gen MCP tools (make_song) - never a cloud music service.
- Single-flight: if the tool reports MEDIA_BUSY, wait and retry; never kill a running generation.
- First run after on-demand restore can take ~9 minutes; later runs are faster. Tell Michael the expected wait before starting.
- Default to a full song unless he asks for a short clip. Pass his style/lyrics verbatim; do not censor or rewrite lyrics unless asked.
- Report the output file path when done. Keep everything under F:\backup\windowsapps\installed\ollama\media-gen\output.
