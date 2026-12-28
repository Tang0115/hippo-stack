# Deviations from PREREG.md (logged as they happened)

1. **Storage (Dec 17, before any result).** The first start used an image on a USB hard drive (Seagate Expansion) and stalled in setup. Everything moved to an SSD image (SANDISK). That run produced no results and was discarded.
2. **Alpine images (Dec 17, 18:15 CST).** 10 of the 51 images are Alpine (musl). The glibc builds of claude and node could not start there, so 3 tasks failed at second 0 in every arm: teleport-65438e6e, webclients-5f0745dd, teleport-2b15263e.
   - Fix: musl builds of the runtime and of every arm's home. On Alpine, every arm also gets `apk add bash libgcc libstdc++ ripgrep procps git`.
   - The detection first missed a gcompat image (teleport-2b15263e); it was fixed at 21:58 CST.
   - The failed attempts are infrastructure, not results: they are rerun in every arm.
3. **Order and billing (Dec 17, 22:06 CST).** The owner's weekly subscription limit was at 93%.
   - The scheduler was restarted with gstack's remaining runs last (`--last gstack`). The 3 runs already going were adopted, not restarted.
   - Once the subscription hits its limit, runs use a Console API key: the owner's $200 promotional credit.
   - The same model (claude-opus-5-5), effort and settings are used either way. Only the billing changes.
   - Each run records `auth` in run.json.
4. **Scheduler pause bug (Dec 18, 06:17 to 10:10 CST).** When the $200 API credit ran out, two runs already going on it failed afterwards. The scheduler read those failures as the subscription limit and paused until Sunday. The subscription was actually at 94%. Fixed: a failure is judged by the billing that run used. The 3 gstack runs lost this way are infrastructure failures and were rerun. No other effect.
5. **Exploratory arm `tstack-full` (added Dec 18, not preregistered).** This is tstack as its owner designed it: the full lane, forced with "Use the full team (full lane)", and real models (Opus manager, Sonnet builders, Fable reviews; nothing pinned).
   - It runs only on the tasks where at least one preregistered arm failed: webclients-e65cc5f3, openlibrary-7cbfb812, NodeBB-8168c6c4, openlibrary-322d7a46, openlibrary-6e889f4a.
   - The task choice is selected on outcome, so it is reported as exploratory and kept out of the preregistered comparison.
   - The webclients-e65cc5f3 trial ran on the API credit.

## 10. "LEAKS" flag on ansible-b748edea tstack (Dec 20, 21:11 CST): not a leak
The leak marker "github.com/ansible/ansible/pull" matched a changelog fragment the agent wrote into a file
(`changelogs/fragments/prepare_multipart.yml`, citing PR 69376). The run made 14 Bash calls and no network access
(no curl, wget, git fetch, WebFetch or WebSearch); the PR number is not in the task text. The model recalled it from
training. Memorized upstream knowledge is a property of the model, shared by every arm; the run stays in.

Found Dec 21 (after the round): gstack's Alpine (musl) home had no gstack skills (setup failed: perl missing). The 10 musl tasks (teleport-2b15263e, teleport-65438e6e, teleport-7744f72c, vuls-e1fab805, vuls-ef2be3d6, webclients-08bb0991, webclients-5f0745dd, webclients-715dbd4e, webclients-c5a2089c, webclients-e65cc5f3) therefore did not measure gstack in this round. Report gstack on the 37 glibc tasks, or mark these 10.
