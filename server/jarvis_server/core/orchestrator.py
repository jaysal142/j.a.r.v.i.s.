"""
The conversation loop — built in Phase 1.

Will: receive a user message -> build the prompt from session history
(core/session.py) + retrieved memory (memory/) -> call the configured
LLMBackend (llm/factory.py) -> persist the exchange (storage/) -> return
the response. Phase 2 extends this with the tool-calling loop.
"""
