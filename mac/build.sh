#!/bin/bash
# Monta "mac/Hackintosh Builder Free.app" (Intel e Apple Silicon, macOS 11 ou mais novo).
# Uso: build.sh PASTA_OPENCORE [debug]     PASTA_OPENCORE = release oficial extraída (Utilities/macserial)
set -euo pipefail
cd "$(dirname "$0")"
OC="$1"; MODE="${2:-release}"
APP="Hackintosh Builder Free.app"; FLAGS=(-O)
[ "$MODE" = debug ] && { APP="build/debug/$APP"; FLAGS=(-D HBF_DEBUG); }
VERSION=$(sed -n 's/^APP_VERSION = "\(.*\)"/\1/p' ../app/__init__.py)
rm -rf "$APP"; mkdir -p build "$APP/Contents/MacOS" "$APP/Contents/Resources"
SRC=(Sources/*.swift)
[ "$MODE" = debug ] || SRC=($(ls Sources/*.swift | grep -v Tests.swift))
for a in x86_64 arm64; do
  swiftc "${FLAGS[@]}" -swift-version 5 -target $a-apple-macos11.0 "${SRC[@]}" -o build/hbf-$MODE-$a &
done
wait %1; wait %2
lipo -create build/hbf-$MODE-x86_64 build/hbf-$MODE-arm64 -output "$APP/Contents/MacOS/HackintoshBuilderFree"
[ "$MODE" = debug ] || strip -x "$APP/Contents/MacOS/HackintoshBuilderFree"
cp Resources/efi-helper.sh "$OC/Utilities/macserial/macserial" "$APP/Contents/Resources/"
cp ../NOTICE.md ../LICENSE "$APP/Contents/Resources/"
[ -f Resources/AppIcon.icns ] && cp Resources/AppIcon.icns "$APP/Contents/Resources/"
python3 - "$APP/Contents/Resources/layouts.json" <<'PY'
import json, runpy, sys
data = runpy.run_path("../engine/Scripts/datasets/codec_layouts.py")["data"]
json.dump({k: [[l.id, l.comment] for l in v] for k, v in data.items()}, open(sys.argv[1], "w"), separators=(",", ":"))
PY
cat > "$APP/Contents/Info.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleIdentifier</key><string>com.d3tecnologia.hackintosh-builder-free</string>
<key>CFBundleName</key><string>Hackintosh Builder Free</string>
<key>CFBundleExecutable</key><string>HackintoshBuilderFree</string>
<key>CFBundleIconFile</key><string>AppIcon</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>$VERSION</string>
<key>CFBundleVersion</key><string>$VERSION</string>
<key>CFBundleDevelopmentRegion</key><string>pt-BR</string>
<key>CFBundleLocalizations</key><array><string>pt-BR</string><string>en</string></array>
<key>LSMinimumSystemVersion</key><string>11.0</string>
<key>NSHighResolutionCapable</key><true/>
<key>NSPrincipalClass</key><string>NSApplication</string>
</dict></plist>
PL
xattr -cr "$APP"
codesign --force -s - "$APP/Contents/Resources/macserial"
codesign --force -s - "$APP"
codesign --verify --strict "$APP"
du -sh "$APP"
