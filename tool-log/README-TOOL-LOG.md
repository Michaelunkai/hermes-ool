# Hermes tool log (for agents)
tool-events.jsonl: one JSON per tool call. Fields: ts, event, tool, cmd_type
(program name / file extension / arg key names only), status, duration_ms,
result_bytes, error_class. NO prompts, NO arg values, NO content, NO secrets.
Rotated at 5MB, 3 kept. Summarize: python tool-log-summary.py
Use it to find failing/slow tool+cmd_type patterns and fix them.
