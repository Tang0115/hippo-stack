# hippostack design playbook: new look, redesign, "show me options"

The owner picks the look; you show real options, built from the real screen. Motion only if asked.
`<home>` = your home folder in full. `<ev>` = `.hippostack/evidence/<job-id>/`.

## 1. Ground it (before any option)
1. Pick the screen users spend most time on. Read its markup and styles once.
2. Write `<ev>/design/ground.md`, five lines: who uses it; where and in what light (this sets
   light or dark first, not the product category); the one task on the screen; what must stay
   (logo, brand color, anything the owner likes); the owner's own words about the feel.
3. Brief items: `B1 three options shown side by side`, `B2 the pick applied to <screens>`, one
   E item each for empty, longest content, error, dark mode, phone width, every other screen
   sharing the styles. Shoot the current screens now as `<screen>-before` into `<ev>/look`.

## 2. Three directions (`<ev>/design/directions.md`)
For A, B and C, four lines each: a name; type (faces, scale ratio, body size); color roles
(ground, ink, the one accent and where it goes); layout (density, grouping, what leads).
- Each pair differs in at least two of type, color, layout. Swap two headlines: if nobody would
  notice, they are too close; redo the weaker one.
- Each choice cites a ground.md line. None lands on a stock look: look-rules "AI tells", cream +
  serif + rust, near-black + one neon, white + purple gradient.

## 3. Build each as the real screen
1. `<ev>/design/option-a/index.html` (b, c): the screen's real markup and real content (copied
   from the app, plus its longest real value). One stylesheet run by CSS variables. Content
   in `<main>`; dark styles under `@media (prefers-color-scheme: dark)`.
2. Same content and same main action in all three; only the design differs. Show the empty,
   error and long-item states, and focus and disabled on controls, on the same page.
3. Fonts the app already loads, or a file in the option folder. No placeholder text. iPhone
   app: same, shot with `viewport: { width: 390, height: 844 }`; apply in Swift (`iphone.md`).

## 4. Shoot (`.hippostack/journeys/design-options.mjs`)
One `launchWeb('file://<ev>/design/option-a/index.html', { evidenceDir: '<ev>/design/shots' })`;
for each option `page.goto` its file, then `expectVisible(page, evidence, 'B1-option-a', 'main')`
(the shot also saves `-dark` and `-phone` and checks contrast and fit). Record `checkLook`
findings as `look-*`. Fix every `auto-*` and `look-*` failure before showing: the owner should
judge taste, not bugs. Then score each option on the checklist below.

## 5. Ask
`node <home>/.claude/hippostack/drivers/report-page.mjs <project> <job-id>` puts all renders on one
page. In the report: one line per option (the feel, what it costs), your pick and why. Ask:
"A, B, C, or a mix (for example A's type with C's colors)?" Wait for the answer. A mix gets
one more round, of the mixed option only.

## 6. Apply and prove
1. Move the pick's variables into the app's theme, then restyle components. Styles only.
2. Shoot each changed screen as `<screen>-after` into `<ev>/look` (paired with its `-before`).
   Record B2 and each E item with `expectVisible`/`expectText` in that state.
3. `node <home>/.claude/hippostack/drivers/regress.mjs <project> <job-id>`: every old journey still
   passes. Then `trace.mjs`: every item `pass`.
4. Save the direction in `.hippostack/rules.md` as numbered rules (sizes, spacing, accent, radius).

## Taste checklist (each option, then the finished app)
- **Type:** two faces at most; sizes from one ratio (1.2 to 1.333), 4 to 6 sizes in all; body
  16px or more; hierarchy by size and weight, not capitals; lines 45 to 75 characters; numbers
  in tables use tabular figures.
- **Spacing:** one base step (4 or 8); every gap a multiple; gaps inside a group smaller than
  between groups; more space above a heading than below it.
- **Color roles:** ground, surface, ink, muted ink, line, one accent, danger, success. The accent
  marks only the main action and where you are. Dark mode is its own palette (raised surfaces
  lighter, text off-white, accent softened), not an inversion.
- **Contrast:** text 4.5:1; large text, icons, field borders 3:1; both modes; never color alone.
- **Alignment:** one left edge per column; numbers right-aligned; icons centered on the text line.
- **States:** hover, pressed, visible focus ring, disabled, loading that holds the layout, empty
  with a next step, errors that say what to do.
- **Content:** 0, 1 and 200 items; the longest real name; a three-line title; a missing image.
  Nothing clips, overlaps or jumps.
- **Restraint:** one radius scale (inner = outer minus gap); shadows offset, never glows; a card
  only when the card is the thing you act on; cut whatever doesn't help the one task.
