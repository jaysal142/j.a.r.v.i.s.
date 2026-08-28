# Phase 4 — Voice I/O

**Duration estimate:** Weeks 20-30
**Note:** Outlined at lower detail than Phases 0-3 — will get a full step-by-step spec (matching the depth of `phase-0` through `phase-3`) once Phase 3 is done and this phase is about to start, since tooling/hardware choices are likely to shift by then.

## Objective
JARVIS becomes voice-interactive: wake word → speech in → LLM (already built) → speech out, running through a real physical client device (the Echo Dot/Pi transplant).

## Key Steps (outline)
- Pick and benchmark local STT (whisper.cpp or faster-whisper) for latency on your hardware
- Pick and benchmark local TTS (Piper for speed, or Coqui/XTTS for quality — likely a real tradeoff worth testing both)
- Pick a wake-word engine (openWakeWord or Porcupine) and train/select a wake phrase
- Implement `voice/stt/`, `voice/tts/`, `voice/wakeword/` concrete backends against the Phase 0-era interfaces
- Perform the Echo Dot teardown, transplant a Raspberry Pi, get it running as a thin audio client (`client/jarvis_client/`)
- Build the audio streaming path: client mic → server STT → orchestrator → server TTS → client speaker
- Measure and tune end-to-end latency (wake → response start) — this is the make-or-break UX metric for this phase

## Done Criteria (outline)
- Say the wake word from across the room, ask a question, get a spoken answer, at a latency that feels usable (not scientifically defined yet — you'll know it when you feel it, but target sub-3-second wake-to-response-start as a starting bar)
- Works reliably through the physical Echo Dot/Pi device, not just a laptop mic for testing

## Flagged Unknowns
- Real teardown feasibility of your specific Echo Dot revision (mic array wiring, speaker impedance matching with the Pi's audio output) — needs hands-on investigation, hard to fully plan on paper
- Whether local STT/TTS latency on your hardware is fast enough for natural conversation, or whether it forces a smaller/faster model tradeoff
