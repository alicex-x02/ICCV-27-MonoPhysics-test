#!/bin/bash
set -euo pipefail
cd /workspace/tools/blender
url=https://download.blender.org/release/Blender4.5
b=blender-4.5.14-linux-x64
curl -fsSL "$url/blender-4.5.14.sha256" | grep -F "$b.tar.xz" > linux.sha256
test -f "$b.tar.xz" || curl -fsSL --retry 4 -C - "$url/$b.tar.xz" -o "$b.tar.xz.part"
test -f "$b.tar.xz" || mv "$b.tar.xz.part" "$b.tar.xz"
sha256sum -c linux.sha256
test -x "$b/blender" || tar xf "$b.tar.xz"
"$b/blender" -v
