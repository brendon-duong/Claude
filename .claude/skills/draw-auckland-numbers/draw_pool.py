"""THE ONLY WAY to take Auckland numbers from Curia's shared pool sheet.

One run does all three steps together, then checks them. They cannot be done separately:
  1. find the next unused row from the LIVE sheet (colours + file name), never from local files
  2. shade every drawn row green (#c6efce) on Curia's sheet
  3. rename the file "... USE FROM <next ID>", keeping the rest of Curia's wording (e.g. the GAP note)
Then it re-reads the sheet and fails loudly if the shading or the name didn't stick.

usage:  python3 .claude/skills/draw-auckland-numbers/draw_pool.py N            # dry run: shows what it would take
        python3 .claude/skills/draw-auckland-numbers/draw_pool.py N --commit   # takes N numbers, writes draw_<firstID>.json in the current dir
Numbers come back as "0xx xxx xxxx" (leading 0).
"""
import sys, re, json, urllib.parse, time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gs

P = '1Ujyi7pTyl1K5lIftd0YW6xKn5CejbuKjdAyL8FTdwo4'
TAB = 'Auckland City Numbers December '
SHEET_ID = 1746604008
GREEN = {'red': 0.776, 'green': 0.937, 'blue': 0.808}
Q = urllib.parse.quote(f"'{TAB}'")
BASE = f'https://sheets.googleapis.com/v4/spreadsheets/{P}'


def fmt(d):
    d = re.sub(r'\D', '', str(d))
    d = d if d.startswith('0') else '0' + d
    return f'{d[:3]} {d[3:6]} {d[6:]}'


def colours(a, b):
    r = gs.call('GET', f'{BASE}?ranges={Q}!A{a}:A{b}&fields=sheets.data.rowData.values(effectiveFormat.backgroundColor)')
    rows = r['sheets'][0]['data'][0].get('rowData', [])
    out = []
    for x in rows:
        c = (x.get('values') or [{}])[0].get('effectiveFormat', {}).get('backgroundColor', {})
        # Sheets omits zero channels: {'red': 1} is pure RED (Curia's mark), not white. Empty = default white.
        out.append(bool(c) and not all(round(c.get(k, 0), 2) == 1 for k in ('red', 'green', 'blue')))
    out += [False] * (b - a + 1 - len(out))
    return out  # True = shaded (used by Curia or us)


def title():
    return gs.call('GET', f'{BASE}?fields=properties.title')['properties']['title']


def main():
    n = int(sys.argv[1]); commit = '--commit' in sys.argv
    t = title()
    m = re.search(r'USE FROM(?: ROW)? (\d+)', t)
    assert m, f'file name has no "USE FROM": {t!r}'
    named = int(m.group(1))
    lo = max(2, named - 3000); hi = named + 20000
    shaded = colours(lo, hi)
    last = max(i for i, s in enumerate(shaded, lo) if s)
    start = last + 1                      # first row after the last shaded row
    end = start + n - 1
    vals = gs.call('GET', f'{BASE}/values/{Q}!A{start}:B{end}')['values']
    assert len(vals) == n and all(len(v) >= 2 and v[1].strip() for v in vals), 'pool has blanks / ran out'
    first_id = int(vals[0][0]); next_row = end + 1
    nxt = gs.call('GET', f'{BASE}/values/{Q}!A{next_row}:A{next_row}')['values'][0][0]
    new_title = re.sub(r'USE FROM(?: ROW)? \d+', f'USE FROM {nxt}', t)
    print(f'file name now : {t}')
    print(f'last shaded row {last}; taking rows {start}-{end} = IDs {first_id}-{vals[-1][0]} ({n})')
    print(f'new file name : {new_title}')
    if start - 1 < named - 5:
        print(f'!! sheet name says USE FROM {named} but shading ends at row {last}; stopping, check with Brendon'); sys.exit(1)
    if not commit:
        print('DRY RUN: nothing written'); return
    gs.batch(P, [
        {'repeatCell': {'range': {'sheetId': SHEET_ID, 'startRowIndex': start - 1, 'endRowIndex': end,
                                  'startColumnIndex': 0, 'endColumnIndex': 2},
                        'cell': {'userEnteredFormat': {'backgroundColor': GREEN}},
                        'fields': 'userEnteredFormat.backgroundColor'}},
        {'updateSpreadsheetProperties': {'properties': {'title': new_title}, 'fields': 'title'}},
    ])
    out = [[int(v[0]), fmt(v[1])] for v in vals]
    fn = f"draw_{first_id}.json"  # current dir: run from the scratchpad, never commit
    json.dump(out, open(fn, 'w'))
    time.sleep(2)
    # verify from the live sheet, not from the write response
    chk = colours(start, next_row)
    assert all(chk[:-1]), 'GREEN DID NOT STICK on every drawn row'
    assert not chk[-1], f'row {next_row} is shaded but should be the next free row'
    assert title() == new_title, 'FILE NAME DID NOT UPDATE'
    print(f'VERIFIED: rows {start}-{end} green, row {next_row} free, file name = {new_title}')
    print(f'numbers saved to {fn}')


main()
