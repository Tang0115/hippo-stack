# Look rules

Whether it *looks* right, not just works. The tester runs `checkLook` (automatic) and then
reviews the screenshots against this list. Findings are sorted **Broken / Ugly / Fragile** like
other visual findings.

## Automatic (`checkLook` in the harness)
- `low-contrast` Text must stand out from its background (4.5:1, or 3:1 for large text).
- `gradient-text` No gradient-filled text. It's an AI tell and hurts reading.
- `emoji-icon` No emoji used as icons in buttons or links; use real icons or words.
- `tiny-target` Anything clickable is at least 24×24px (44px on touch screens is better).

## By eye (screenshot review)
- **Spacing:** the same gaps between the same kinds of things; nothing cramped against an edge.
- **Alignment:** things that belong together line up; no element a few pixels off.
- **Hierarchy:** one clear main action per screen; headings clearly bigger than body text.
- **Consistency:** the same button, card or input looks the same everywhere.
- **States:** hover, focus, disabled, loading, empty and error states exist and look intentional.
- **Text fits:** no clipped words, no text over images without contrast, no orphaned single words
  in buttons.
- **Dark mode / small screens:** if the app has them, they get the same review.

## AI tells (make it look machine-made)
Purple-to-blue gradients, glows and glossy blobs, gradient text, emoji labels, "New ✨" badges,
uppercase tracked micro-labels everywhere, pulsing dots, everything in rounded cards, generic
hero copy ("Unlock the power of…"), evenly spaced three-column feature grids with icons.

## Fixing
- Broken and Ugly findings in what the job changed: fix in the same job (fast lane is fine).
- Findings in parts the job didn't touch: list them in the report under NOT TESTED / RISKS.
- Anything that changes the app's overall style (colors, fonts, layout system): ask the owner.
- For a bigger redesign, the `unslop` or `impeccable` skills do this properly; suggest them.
