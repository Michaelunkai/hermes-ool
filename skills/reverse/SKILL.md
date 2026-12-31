---
name: reverse
description: "Reverse-engineer the prompt behind an image, song, video, or text output."
version: 1.0.0
platforms: [windows]
metadata:
  hermes:
    tags: [reverse-prompt, prompt]
---
# Reverse prompt
Given an output (image, audio description, video, text), reconstruct the most likely original prompt:
- Return the reconstructed prompt first, copy-ready, then a short breakdown (subject, style, technical parameters) only if useful.
- Note uncertainty honestly; do not invent parameters that cannot be inferred.
- Match the target tool's syntax when known (ACE-Step tags, LTX/ComfyUI phrasing, Midjourney flags, etc.).
