"""
Phase 0.5 — proof of life.

Starts llama-server.exe (the chosen backend: llama.cpp + Vulkan), sends one
prompt over HTTP using its OpenAI-compatible chat completions endpoint,
prints the response, then terminates the server process.

This is intentionally a plain script, not yet the real LLMBackend class —
that comes in Phase 1 (llm/llama_cpp_vulkan_backend.py), once it needs to
live inside the async orchestrator rather than run standalone. But the
HTTP call pattern here is exactly what that class will do internally.

Usage:
    uv run python scripts/proof_of_life.py

After running, check Task Manager's "Dedicated GPU memory usage" for your
Arc B580 — confirm it climbs while the server is running and drops back
down after this script exits and the process is killed.
"""

import subprocess
import time

import httpx

LLAMA_SERVER_EXE = r"C:\llama-vulkan\llama-server.exe"
MODEL_PATH = r"C:\models\Qwen2.5-7B-Instruct-Q4_K_M.gguf"
SERVER_URL = "http://127.0.0.1:8080"


def main():
    print("Starting llama-server...")
    proc = subprocess.Popen(
        [
            LLAMA_SERVER_EXE,
            "-m", MODEL_PATH,
            "-ngl", "99",
            "--port", "8080",
        ],
    )

    try:
        # Wait for the server's HTTP endpoint to come up
        print("Waiting for server to be ready...")
        for _ in range(60):
            try:
                r = httpx.get(f"{SERVER_URL}/health", timeout=2)
                if r.status_code == 200:
                    break
            except httpx.ConnectError:
                pass
            time.sleep(1)
        else:
            raise RuntimeError("llama-server did not become ready in time")

        print("Server ready. Sending a test prompt...")
        response = httpx.post(
            f"{SERVER_URL}/v1/chat/completions",
            json={
                "model": "qwen2.5-7b-instruct",
                "messages": [
                    {"role": "user", "content": "In one sentence, who are you?"}
                ],
            },
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        print("\n--- Response ---")
        print(data["choices"][0]["message"]["content"])
        print("----------------\n")

    finally:
        print("Shutting down llama-server...")
        proc.terminate()
        proc.wait(timeout=10)
        print("Done. Check Task Manager to confirm VRAM was released.")


if __name__ == "__main__":
    main()
