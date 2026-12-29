#!/usr/bin/env bash
# Generates Dewly.xcodeproj and opens it. Run from anywhere:
#   phone-app/ios/scripts/bootstrap.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if ! xcode-select -p >/dev/null 2>&1 || ! xcodebuild -version >/dev/null 2>&1; then
  echo "Xcode is missing. Install it from the App Store, open it once, then run this again." >&2
  exit 1
fi
xcodebuild -version | head -1

if ! command -v xcodegen >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    echo "Installing XcodeGen with Homebrew"
    brew install xcodegen
  else
    echo "XcodeGen is missing. Install Homebrew (https://brew.sh) and run: brew install xcodegen" >&2
    exit 1
  fi
fi

xcodegen generate
echo "Testing the core package"
(cd Packages/DewlyCore && swift test)
[ "${1:-}" = "--no-open" ] || open Dewly.xcodeproj
