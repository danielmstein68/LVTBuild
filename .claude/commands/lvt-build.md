---
description: Run the full LVTBuild pipeline for a city, from its parcels to extra housing units per year under a land value tax shift.
argument-hint: [city, state]
---

Invoke the `build-city` skill for: $ARGUMENTS

Read `.claude/skills/build-city/SKILL.md` before doing anything else, then follow its pipeline in order. It calls the `setup-zoning` skill (`.claude/skills/setup-zoning/SKILL.md`) if the city has no zoning setup yet.

If `$ARGUMENTS` is empty, ask the user which city to run. Ask the up-front questions from the skill before touching any data.
