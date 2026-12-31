---
name: video
description: "Generate a video locally via the media-gen MCP (LTX / ComfyUI) on the RTX 5080."
version: 1.0.0
platforms: [windows]
metadata:
  hermes:
    tags: [video, ltx, comfyui, media-gen]
---
# Video generation (local)
Use the media-gen MCP tools (make_video) - never a cloud video service.
- Single-flight GPU: song and video share one GPU lock. If MEDIA_BUSY, wait; never kill a running generation.
- First restore of LTX weights can take 6-10 minutes. Warn Michael before starting a long run.
- Pass his prompt verbatim unless he asks you to improve it (see the prompt skill).
- Report the output file path when done.
