# Resume notes — rewrite of Realization Document (my scope)

Written 2026-12-07, paused at rate-limit cutoff before any work started.

## Task (from user)

Rewrite `docs/HouseMe! – Realization Document (Intelligent Technologies, Room 1).docx`
as a **Markdown file**, but covering **my** scope instead of Room 1:

- common area
- front entrance
- Blender design
- GitHub repos
- GitHub setup (projects, repos, boards, etc.)

Constraints:
- First person ("I did...").
- Exact same style/structure/tone as the provided .docx.
- Output as `.md`.

## Status

Nothing done yet. No files created or changed. Clean checkpoint.

## Next concrete steps

1. Extract text from the source .docx to learn its exact structure and style:
   `cd /home/yayky/projects/FontysProjects/Chall_3 && python3 -c "..."` (docx = zip,
   read `word/document.xml`) or `pandoc <file> -t markdown`. The filename contains
   `!`, spaces, parentheses, commas and an en dash — quote it.
2. Map its section skeleton 1:1, then refill each section with my scope
   (common area, entrance, Blender, GitHub repos + GitHub project setup).
3. Gather the real evidence from this repo instead of inventing it:
   - `firmware/houseme_node` — three-board build (room1 / common / entrance+cam+solar)
   - entrance test sketch + camera picture viewer (commits `86c730e`, `36ea1b0`)
   - door RGB LED work (commits `3929b9d`, `e84b6e8`)
   - sensor test results already in memory: `common-node-test-results.md`
     (2026-11-27: BME/KY-016/leak OK; MH-Z19C shorted, TSL2561 SCL dead, no PIR/INA226)
   - hardware constraints: `borrow-only-hardware.md` (4 ESP32, serial VC0706 cam,
     no Pi, no powerbank — USB charger)
   - GitHub: `git remote -v`, repo list, any project boards / issues
4. Write to `docs/Realization-Document-Common-Entrance-Blender-GitHub.md`
   (confirm filename with user if they care).

## Unverified / open

- Blender design assets: not yet located in the repo. Find them (or ask the user
  where the .blend / renders live) before writing that section.
- GitHub Projects setup: need the actual org/repo/board names — check `gh` CLI.
- Source .docx is untracked in git (`?? docs/HouseMe!...docx`), so it exists but has
  never been committed; don't assume an earlier version is in history.
