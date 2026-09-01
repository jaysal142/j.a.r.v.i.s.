"""
Reads settings.llm.backend and returns the matching concrete LLMBackend
implementation. Built in Phase 1, once llama_cpp_vulkan_backend.py exists.

def get_llm_backend(settings: Settings) -> LLMBackend:
    if settings.llm.backend == "llama_cpp_vulkan":
        from jarvis_server.llm.llama_cpp_vulkan_backend import LlamaCppVulkanBackend
        return LlamaCppVulkanBackend(settings.llm)
    raise ValueError(f"Unknown LLM backend: {settings.llm.backend}")
"""
