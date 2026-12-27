# Worst-case values

Real users type these. Use them wherever a feature shows or stores user text or numbers.
Enter them through the UI or test fixtures, never by editing a real database.

## Text
- Very long, no spaces: `Supercalifragilisticexpialidocious` repeated 10 times
- Long with spaces: a 500-character paragraph
- German compound: `Donaudampfschifffahrtsgesellschaftskapitän`
- Accents: `Zoë Ångström-Núñez`
- Chinese / Japanese: `数据可视化仪表板` / `東京都渋谷区`
- Right-to-left: `مرحبا بالعالم` and mixed `Hello مرحبا 123`
- Emoji and joined emoji: `🎉`, `👩🏽‍💻`, `🏳️‍🌈`
- Only spaces: `   `
- Markup-looking: `<b>bold</b>` and `<script>alert(1)</script>` (must show as text, never run)
- Quotes and apostrophes: `O'Brien "the" Great`
- One character: `a`

## Numbers
- `0`, `-1`, `0.1 + 0.2`, `1e21`, `2147483647`, `9007199254740993`
- Plurals: 0 items, 1 item, 2 items (check the wording)

## Amounts and dates
- Money: `0.00`, `1000000.00`, a currency with no decimals (JPY)
- Dates: Feb 29, Dec 31 → Jan 1, a different time zone, daylight-saving change day

## Layout states to combine with the above
- Window 320px wide, 200% zoom, dark mode, right-to-left layout

Sort findings: **Broken** (wrong data, crash, lost input), **Ugly** (overlap, clipping, cut
words), **Fragile** (works now, breaks with slightly more data).
