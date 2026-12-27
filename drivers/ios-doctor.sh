#!/usr/bin/env bash
# hippostack iPhone prerequisite check. Reports only; installs nothing.
# Output lines: XCODE: ok|missing   SIMCTL: ok|missing   DEVICECTL: ok|missing   SIMULATORS: <n>|-
xcode_path="$(xcode-select -p 2>/dev/null || true)"
if [[ "$xcode_path" == *Xcode*.app* ]]; then echo "XCODE: ok ($xcode_path)"; else echo "XCODE: missing (only command line tools at: ${xcode_path:-none})"; fi
if xcrun --find simctl >/dev/null 2>&1; then
  echo "SIMCTL: ok"
  echo "SIMULATORS: $(xcrun simctl list devices available 2>/dev/null | grep -c 'iPhone')"
else
  echo "SIMCTL: missing"; echo "SIMULATORS: -"
fi
if xcrun --find devicectl >/dev/null 2>&1; then echo "DEVICECTL: ok"; else echo "DEVICECTL: missing"; fi
echo "NOTE: if anything is missing, ask the owner before installing Xcode. Until then report iPhone as NOT TESTED."
exit 0
