---
name: draw-auckland-numbers
description: The only way to take Auckland (or any Curia shared-pool) phone numbers for a call sheet. Use whenever numbers are drawn, topped up, re-allocated or replaced from Curia's shared pool sheet. Draws, shades green and renames the file in one run, then verifies.
---

# Drawing numbers from Curia's shared pool

## Why this exists: a mistake that kept happening

- **14 Dec 2026.** Brendon: *"Remember to highlight all the numbers in green that you've used
  and change the title to what number you get up to."*
- **15 Dec.** The Tuesday block (rows 10002–15776) was shaded on a private copy
  (1lL4_cRf0…, now deleted), not on Curia's sheet. Curia couldn't see it, used the same rows,
  and the numbers were dialled twice.
- **21 Dec.**
  - Reza asked "what row are you guys up to… it hasn't been updated in a while".
  - We had to replace the whole call sheet from row 22000.
  - Reza then had to rename Curia's file himself ("Note the name on the file and update
    accordingly").
  - Brendon: *"You've made this mistake in the past before… You need to fix this and stop
    making this mistake."*

The cause each time was the same. The draw got done, but the green shading and the rename
were treated as separate steps for later, and they were skipped, done on the wrong file, or
went out of step. That is why the script does all three together.

## Colours on Curia's sheet

- **Red = Curia's rows.** Curia always highlights its own used numbers red. Never draw from a
  red row, never re-shade one, and never treat red as free.
- **Green (`#c6efce`) = ours.** Only ever shade green.
- **White = free.** The only rows we may take.

## The rule

Take numbers **only** with the script. Never hand-pick rows, and never shade or rename as a
separate step.

```
cd <scratchpad>          # the numbers file lands here, NOT in the repo
python3 /home/user/Claude/.claude/skills/draw-auckland-numbers/draw_pool.py 200            # dry run
python3 /home/user/Claude/.claude/skills/draw-auckland-numbers/draw_pool.py 200 --commit   # take them
```

It needs `GOOGLE_SERVICE_ACCOUNT_EMAIL` and `GOOGLE_PRIVATE_KEY` in the environment (`gs.py`
reads them; no secrets in the repo).

What it does:

1. Reads the **live** sheet: the file name's `USE FROM N` and the row colours. The next row is
   the one after the last shaded row (Curia red or our green). It never uses local files or
   memory.
2. Shades every drawn row `#c6efce` on Curia's sheet
   (`1Ujyi7pTyl1K5lIftd0YW6xKn5CejbuKjdAyL8FTdwo4`, tab `Auckland City Numbers December `,
   with a trailing space).
3. Renames the **file** in Curia's own format and changes only the number. Keep their wording,
   e.g. `Auckland City Numbers December 2026 - GAP FROM 20500 to 21999 - USE FROM 27001`.
   `USE FROM` is the next free **ID** (ID = row − 1).
4. Re-reads the sheet. It fails loudly if any drawn row isn't green, the next row is already
   shaded, or the file name didn't change.
5. Writes `draw_<firstID>.json` to the current directory as `[[ID, "0xx xxx xxxx"], …]`, with
   the leading 0 already added. Never commit it, because it holds real numbers.

If the dry run says the file name and the shading disagree, or the script stops at any point,
**stop and tell Brendon**. Don't work around it.

## After every draw

- Check the file name in the script's `VERIFIED:` line before telling anyone "done".
- When Brendon asks what row we're up to, read the live file name. Never quote it from memory,
  and never say "nothing to change" without reading it.
- Never message Curia yourself. Give Brendon a short draft to send.
