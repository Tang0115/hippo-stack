# Security checks

**Applies when** the diff touches login, sessions, roles, tokens, cookies, secrets, user text,
or calls to outside or paid services. Grep the diff for:
`auth|login|session|token|cookie|jwt|role|admin|password|secret|api_?key|webhook|upload|fetch\(|exec|eval`

Read the diff, then only the files it names (the router, the middleware a handler relies on).
A finding quotes the exact `path:line` and names who gets hurt and how ("user B reads user
A's invoice by changing `id`"). No named victim and no reachable route: no finding.

1. **Does every new route or action check who is asking?** New handler, server action or
   API route: find its auth guard, on it or on its router. Proof: the route line and the
   router lines with no guard.
2. **Does it check the record belongs to the asker?** A lookup by an id from the request
   (`params.id`, `req.query`, `body.id`) with no owner or team filter in the same query.
   List, detail and download each fetch the record their own way; check each.
3. **Can a user write a field they must not?** Request body spread into a save
   (`...req.body`, `update(body)`, `Object.assign(row, input)`) lets them set role, price,
   owner or plan. Proof: the line plus the field that leaks through.
4. **Does user text reach HTML, SQL, a shell, a path or a URL raw?** Grep
   `innerHTML|dangerouslySetInnerHTML|v-html|html_safe|\|safe`, template strings in SQL,
   `exec(`/`shell=True` with variables, `path.join(` on input, `fetch(` on a user URL.
   Trace the value from request to line. A one-line payload run (`<img src=x onerror>`,
   `../../etc/passwd`) beats an argument.
5. **Are tokens and sessions sound?** Tokens from `Math.random`/`Date.now`; secrets compared
   with `==`/`===`, not a constant-time compare; no expiry check; reset or magic links that
   work twice; sessions kept after logout or password change; OAuth callback that skips
   `state`; session cookie missing `HttpOnly`, `Secure` or `SameSite`.
6. **Did a secret land somewhere readable?** Keys in source or a committed `.env`; secrets in
   logs, error bodies or URLs; a key in a `NEXT_PUBLIC_`/`VITE_`/`EXPO_PUBLIC_` variable, which
   ships to the browser. Grep `(sk|rk)_live_|BEGIN .*PRIVATE KEY|log.*(token|secret|password)`.
7. **Is a webhook trusted before its signature is checked?** The body is used, or verified
   after JSON parsing, which changes the bytes the signature covers.
8. **Can a stranger run up the bill?** A paid call (LLM, SMS, email, maps) reachable without
   login, rate limit or cap, or wrapped in a retry or loop with no max. Proof: the call line
   and the route that reaches it.
9. **Is model output trusted?** LLM output fetched as a URL, rendered as HTML, run as SQL or
   shell, or saved with no shape check.

## Not findings
- Hardening wishes with no attack path (CSP, extra headers, more logging).
- `Math.random` for jitter, sampling, animation or ids that grant no access.
- The user's own data sent to the AI provider they set up.
- Re-validating inside the app data already checked at the edge.
- "Could be abused if..." when no real user can reach the line.
