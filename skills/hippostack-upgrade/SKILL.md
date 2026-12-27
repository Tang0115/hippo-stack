---
name: hippostack-upgrade
description: "Install hippostack on this computer or update it from the owner's GitHub repo, then run hippostack's own tests. Also offers to share hippostack's local self-improvements back to GitHub (asks first). Use for: upgrade hippostack, update hippostack, install hippostack, hippostack upgrade."
---

# hippostack-upgrade

Repo: `https://github.com/Tang0115/hippo-stack`. Home on this computer: `~/.claude/hippostack` (a link to
the clone).

## Not installed yet (no `~/.claude/hippostack`)

Tell the owner the plan in one line, then:
```
git clone https://github.com/Tang0115/hippo-stack.git ~/hippostack && ~/hippostack/setup.sh
```
`setup.sh` installs Playwright and its browser, links the skills, adds the guard-rail hooks
and hides overlapping gstack/pstack skills, then runs the tests. Report the result in plain words.

## Installed: update

Run `~/.claude/hippostack/upgrade.sh`. It:
1. refuses if hippostack has uncommitted changes (someone is editing it) and says so;
2. pulls the latest from GitHub, replaying hippostack's local self-improvements on top;
3. stops and reports if that replay conflicts (no changes are lost; `git rebase --abort` ran);
4. reinstalls dependencies, links, hooks and overrides;
5. runs the tests and prints `UPGRADE: ok` or `UPGRADE: tests failed`.

Tell the owner, plainly: what's new (from the pulled commit messages), and whether tests pass.
If tests fail, say which and don't hide it.

## Local self-improvements

If `git -C ~/.claude/hippostack log origin/main..HEAD --oneline` lists commits (fixes hippostack made to
itself), list them in plain words and ask: "Share these improvements to your GitHub repo so
your other computers get them?" Push only on yes. The push hook asks too.
