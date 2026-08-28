# Phase 5 — Home Automation & Polish

**Duration estimate:** Weeks 30-40
**Note:** Outlined at lower detail — full spec written when this phase starts.

## Objective
JARVIS can control real devices in your home, and the overall experience gets a polish pass.

## Key Steps (outline)
- Resolve the open decision: Home Assistant as a device abstraction layer, vs. direct-device-control skills (see `02-decisions.md`) — given only 3 lights right now, leaning direct-control unless you expect to add many more devices soon
- Build `WizLightSkill` (`pywizlight`-based, local UDP)
- Build `GoveeStripSkill` (local UDP first, cloud API key fallback per the decisions log)
- Both plug into the existing `Skill` framework from Phase 2 — no new architecture needed, just new skill files
- Calendar/reminders integration (self-hosted where possible, read-only API access to personal accounts otherwise)
- UX polish pass: error recovery phrasing, confirmation flow refinement for device control, persona tuning based on months of real usage

## Done Criteria (outline)
- "Turn on the living room lights" (or similar) actually turns on the WiZ bulbs and Govee strip, through voice, with appropriate confirmation for the pattern established in Phase 2
- A full day's realistic usage (weather, reminders, lights, a document question) doesn't require touching code

## Flagged Unknowns
- Whether the Govee H6110's local control proves reliable in practice, or whether you're leaning on the cloud fallback more than intended
- Whether HA ends up worth adopting once you're staring at real device-control code — revisit the decision with fresh eyes at this point rather than assuming the Phase 0-era call was right
