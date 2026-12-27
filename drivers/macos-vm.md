# Testing a native Mac app inside the VMPal VM

Native Mac apps can't run headless on the owner's Mac, so hippostack tests them inside the
VMPal virtual machine to keep the owner's screen free. **Ask the owner before setting
any of this up.** Until it's set up, report native Mac as NOT TESTED.

## One-time setup (with owner's OK)

1. `vmpal_status`: confirm the VM exists, runs macOS, and agent control is allowed
   (VMPal › VM Settings › AI Agents). If not, tell the owner exactly which switch to flip.
2. `vmpal_take_snapshot` named `hippostack-clean` before installing anything.
3. Check the toolchain inside the VM with `vmpal_exec`: `xcode-select -p`, `swift --version`.
   Missing Xcode in the VM: ask the owner; don't install on your own.
4. Record the VM name, OS version and toolchain in the project's `.hippostack/verify.md`.

## Each test run

1. Build the app (on the host if Xcode is there, else inside the VM from a copy of the
   worktree). Get the `.app` into the VM (shared folder or `vmpal_exec` copy).
2. Launch it in the VM with `vmpal_exec`: `open -n <path>.app`.
3. Drive it with `vmpal_tree` (read elements) and `vmpal_act` (click/type/keys), with `mask`
   set so the owner's input can't interfere. Prefer reading the screen as text; screenshot
   (`vmpal_screenshot`) for evidence at each key step.
4. Apply the same rules as web: global UI rules, `.hippostack/rules.md`, messy-state pass.
5. Save screenshots and a `results.json` in the same shape `Evidence.save()` writes
   (`{summary:{passed,failed}, results:[{ruleId,pass,note}], shots:[...]}`) to
   `.hippostack/evidence/<job-id>/`.
6. Quit the app. Revert to `hippostack-clean` only if the owner agreed to that workflow.
