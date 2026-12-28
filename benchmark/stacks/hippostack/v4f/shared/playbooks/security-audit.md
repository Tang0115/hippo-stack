# Playbook: security audit

For "is it secure", "can someone hack this", "security check". Full lane. The whole app, not
just the last change. Finish line: every way in mapped, every check run, each finding shown to
be real, ranked in plain words, and the safe fixes made and proven.

## Never
- Attack, scan or load-test a live site or a real account. Local app, test data, test logins.
- Put a secret's value in evidence or the report: give its first 4 characters and where it is.
- Make a fix that changes who can see or do what without the owner's yes (step 5).

## 1. Map (`<evidence folder>/map.md`)
1. Every way in: pages, API handlers, form posts, uploads, webhooks, background jobs and timers,
   websockets, CLI commands, desktop app messages. Find them by grepping the router and framework
   patterns. Write down each search and its count.
2. One row per way in: who should be allowed (anyone, signed-in user, owner of the thing, admin),
   what it reads and writes, and where it checks (file:line) or "no check".
3. Where secrets live: env files, config, git history, the code sent to browsers.
Items: `B1 Map covers every way in (n found)`, then one B item per check group below.

## 2. Checks, aimed at the map
- **Who can:** each check runs on the server, says no by default, and confirms the thing is the
  caller's. List, view, edit, delete and download each need one. Change an id: whose data returns?
- **Input into dangerous places:** database queries, shell commands, file paths, raw HTML
  (innerHTML, dangerouslySetInnerHTML, v-html), templates, redirects, server fetches of user URLs.
- **Sessions:** cookies HttpOnly, Secure, SameSite; tokens expire, crypto-random; other sites
  can't trigger changes; login attempts limited; passwords hashed with bcrypt or argon2.
- **Secrets:** none in code, git history, logs, error pages or the browser bundle.
- **Outside pieces:** webhook signatures checked; uploads limited by type and size; dependency
  audit (`npm audit --omit=dev` or the stack's own) kept to what the app's code really reaches.
- **CI:** no workflow runs outside code with secrets (`pull_request_target` plus checkout of
  the PR); no secrets printed; third-party actions pinned to a commit.
- **Desktop:** contextIsolation on, nodeIntegration off, no remote page with system access.

## 3. Finding bar
A finding needs all four: the exact file:line; who can do it (anyone online, any signed-in user,
admin only); what they get, in plain words; proof. Proof is a local reproduction (a test or a
request against the local app with test data), or numbered exploit steps when it can't run
locally. Less than 8 in 10 sure, or no named harm: appendix only.
Each finding becomes an E item (`E4 A signed-in user can't read another user's notes`) with a
test named for it that fails today. Save its run under `<evidence folder>/findings/`.

## 4. Rank
By who can do it and what they get. **Fix now**: anyone, or any user, reaches other people's
data, money or accounts. **Fix soon**: needs a signed-in user or an unusual setup, limited harm.
**Worth knowing**: hardening with no direct harm.

## 5. Fix
- Go ahead when no real user gains or loses anything: escaping output, parameterized queries,
  path checks, signature checks, cookie flags, a leaked secret moved out of code (tell the owner
  to rotate it; you can't).
- Ask first when the fix changes who can see or do what, signs people out, or breaks an
  integration: the choice, your pick and why. Overnight: DECISION NEEDED, no fix.
- Each fix: its E test passes, the area's tests still pass. Run `trace.mjs`. Items waiting
  for the owner stay open there, and the report says which.

## Report
"<n> risks: <a> fix now, <b> fix soon, <c> worth knowing." One plain line each ("anyone could
download any invoice by changing the number in the link"), then fixed or "needs your yes".
What the map covered and what it didn't.
