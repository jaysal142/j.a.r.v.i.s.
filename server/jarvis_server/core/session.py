"""
Per-conversation state — built in Phase 1.

Will: load/append conversation history, track token count against the
model's context window (config.llm.context_window), and truncate oldest
messages when the window fills (see docs/phases/phase-1-text-brain.md
for the truncation-vs-summarization decision).
"""
