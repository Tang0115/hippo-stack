# hippostack iPhone playbook: test and fix an iPhone app

Runs the app in the iOS Simulator from the command line; its window never has to open. `<home>`
= your home folder in full. `<ev>` = `.hippostack/evidence/<job-id>/iphone`.
`ios.mjs` = `node <home>/.claude/hippostack/drivers/ios.mjs`.

## 0. Can we? (ask before installing)
1. `bash <home>/.claude/hippostack/drivers/ios-doctor.sh`. All `ok`: go on.
2. `XCODE: missing`: the command line tools alone can't build or run iPhone apps. Ask the owner:
   "Testing the iPhone app needs Xcode from the App Store (about 15 GB). Install it?" Until
   yes: read the code, fix what is plainly wrong, write the UI tests, report iPhone items NOT
   TESTED. Never install it yourself.
3. Ask before signing in to an Apple account, changing signing, or using a real iPhone.

## 1. A simulator of its own (the owner's simulators and data stay untouched)
1. Once: `xcrun simctl create hippostack-iphone "<newest iPhone from xcrun simctl list devicetypes>"`.
   Save the id it prints, the scheme (`xcodebuild -list`) and the bundle id in `.hippostack/verify.md`.
2. Each run, clean start: `xcrun simctl shutdown <id>; xcrun simctl erase <id>;
   xcrun simctl bootstatus <id> -b` (boots it and waits until ready).
3. Same picture every time: `xcrun simctl status_bar <id> override --time 9:41 --batteryLevel 100`.

## 2. Build, install, launch
1. `xcodebuild -scheme <S> -destination id=<id> -derivedDataPath .hippostack/build build 2>&1 | tail -20`
2. `xcrun simctl install <id> .hippostack/build/Build/Products/Debug-iphonesimulator/<App>.app`
3. Grant what the flow needs, so no system popup blocks it:
   `xcrun simctl privacy <id> grant photos|camera|location|contacts|microphone <bundle>`.
4. `xcrun simctl launch --terminate-running-process <id> <bundle>`. Test data: launch arguments
   the app reads, or `SIMCTL_CHILD_<NAME>=value` before the command to set its environment.
5. Straight to a screen: `xcrun simctl openurl <id> "<scheme>://<path>"`. Video for the report:
   `xcrun simctl io <id> recordVideo <ev>/recording.mp4` in the background, `kill -INT` its pid.

## 3. Prove it (results.json in `<ev>`, ids starting with the item id, same as web)
**Taps need a UI test target** (`xcodebuild -list` shows `<App>UITests`). None: ask the owner.
Add it in `project.yml` (XcodeGen) or Tuist if used; else they add it in Xcode (File > New >
Target > UI Testing Bundle), as hand-edited project files break. Until then only launch, deep
links, pictures and logs are checkable; taps and typing go under NOT TESTED.
1. Name each test after its item: `func test_B1_addsItemToList()`. Find things the way a user
   does (`app.buttons["Add"]`, `app.staticTexts["Milk"]`), assert what shows, and attach a
   picture: `let a = XCTAttachment(screenshot: app.screenshot()); a.lifetime = .keepAlways; add(a)`.
2. One `test_auto_a11y_<screen>()` per changed screen: `try app.performAccessibilityAudit()`
   (iOS 17+). It checks labels, contrast, text sizes and tap areas.
3. Can't find something? `print(app.debugDescription)` prints the accessibility tree. A control
   with no label is a finding, not a reason to tap by position.
4. Run: `xcodebuild test -scheme <S> -destination id=<id> -derivedDataPath .hippostack/build
   -resultBundlePath <ev>/run.xcresult 2>&1 | tail -20` (a new bundle path each run),
   then `ios.mjs xcresult <ev>/run.xcresult <ev>`: results plus the attached pictures.
**Pictures:** `ios.mjs shot <ev> B1-list --device <id>` saves the screen, `-dark` and `-bigtext`
(largest text size), then puts both settings back. A picture proves nothing alone; look at it.
**Logs:** `ios.mjs log <ev> E2-no-save-error <Process> "Save failed" --absent --device <id>`
(no `--absent`: the line must be there). Live: `xcrun simctl spawn <id> log stream --predicate
'process == "<Process>"'`. A new `<App>*.ips` in `~/Library/Logs/DiagnosticReports` is a crash:
fix it before anything counts as passed.
Then `node <home>/.claude/hippostack/drivers/trace.mjs <project> <job-id>`: every item `pass`.

## 4. Fix a bug
1. Reproduce first: a failing `test_B…`, or a deep link plus a picture that shows it.
2. Trace back to the first wrong value (view, view model, stored data) and fix it there.
3. Rebuild, reinstall, rerun: it passes, every other UI test still does, and it stays as the
   guard. Two failed fixes on one idea: test the idea itself.

## 5. Look (every changed screen, from the light, dark and big-text pictures)
Platform navigation and controls where iOS has them; tap areas 44pt or more; text grows with the
size setting without clipping; nothing under the notch or home bar; lists have empty and loading
states; dark mode looks designed, not inverted. Fix what the job broke; overall style changes go
to the owner (`design.md`).

## 6. Clean up
`xcrun simctl status_bar <id> clear; xcrun simctl shutdown <id>`. Keep `hippostack-iphone` for next
time; delete it only if the owner asks. Stop only processes you started.
