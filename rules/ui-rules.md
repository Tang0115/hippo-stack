# Expected UI rules (global)

Rules every user expects, written down because nobody else does. The tester checks each one
that applies to what changed. Rules with an `auto:` id have a ready-made check in
`~/.claude/hippostack/drivers/harness.mjs`; the rest are driven by hand in the journey script.

## Popups, menus, dialogs
- `click-outside-closes` (auto: checkClickOutsideCloses) Clicking outside a menu, dropdown or popover closes it.
- `esc-closes` (auto: checkEscCloses) Esc closes the top popup, menu or dialog.
- `no-stacked-dialogs` (auto: checkNoStackedDialogs) Opening a dialog when one is already open does not stack a second copy.
- `popup-replaces-popup` Opening a different popup while one is open closes or replaces the first; nothing is stuck behind.
- `focus-returns` Closing a popup returns focus to what opened it.

## Actions
- `double-click-once` (auto: checkDoubleClickOnce) Double- or rapid-clicking an action runs it once.
- `busy-state` Slow actions show a loading or disabled state.
- `errors-visible` Failures show a message the user can understand; nothing fails silently.
- `undo-or-confirm` Destructive actions ask first or can be undone.

## Navigation and state
- `back-works` Browser/app back returns to the previous screen without breaking state.
- `refresh-midflow` Refreshing or reopening in the middle of a task doesn't corrupt data.
- `state-persists` Settings and choices the user expects to stick survive a restart.

## Content
- `empty-state` Empty lists and first-run screens look intentional, with a next step.
- `long-text` (auto: checkNoOverflow) Very long names and text wrap or truncate cleanly; nothing overlaps.
- `many-items` Hundreds of items still render and scroll.

## Keyboard and layout
- `tab-order` Tab moves through controls in a sensible order; focus is visible.
- `enter-submits` Enter submits single-field and simple forms.
- `small-window` (auto: checkNoOverflow with width) Shrinking the window or screen doesn't clip or hide controls.

## Messy-state pass
For every changed feature, try it from a clean start **and** from:
1. another window/dialog already open
2. a menu already open
3. halfway through another task
4. right after a failed action
5. right after a restart or refresh
