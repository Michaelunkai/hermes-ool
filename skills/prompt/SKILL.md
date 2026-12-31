---
name: prompt
description: "Craft or improve a prompt (for song/video/image/code) and return only the prompt."
version: 1.0.0
platforms: [windows]
metadata:
  hermes:
    tags: [prompt, prompt-engineering]
---
# Prompt crafting
When Michael asks for a prompt (or uses /prompt style requests):
- Return the finished prompt only, ready to copy/paste - no preamble, no explanation unless he asks.
- Keep his intent, language, and any explicit/uncensored content exactly; improve structure, specificity, style tags, negative prompts where the target tool supports them.
- For song: include genre, tempo, instrumentation, vocal style, structure tags. For video/image: subject, action, camera, lighting, style, aspect/duration hints.
