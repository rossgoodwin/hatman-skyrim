#!/usr/bin/env bash
# Rebuilds the whole mod from source. Linux, ~10 minutes. No Creation Kit, no Skyrim install needed.
#   ./build.sh            everything
#   ./build.sh plugin     scripts, plugin and tests only (seconds)
#   ./build.sh package    zip mod/ into dist/
set -euo pipefail
cd "$(dirname "$0")"; export HATMAN_ROOT="$PWD"; PY="${PYTHON:-build/venv/bin/python}"
deps() {
  mkdir -p deps build/nif art/tex art/render mod/{meshes/hatman,textures/hatman,sound/fx/hatman,scripts,seq}
  [ -d deps/nifly ]    || git clone -q --depth 1 https://github.com/ousnius/nifly deps/nifly
  [ -d deps/formkeys ] || git clone -q --depth 1 https://github.com/Mutagen-Modding/Mutagen.Bethesda.FormKeys deps/formkeys
  [ -d build/venv ] || [ -n "${PYTHON:-}" ] || { python3 -m venv build/venv; build/venv/bin/pip -q install bpy numpy scipy pillow scikit-image svgpathtools cairosvg etcpak; }
  [ -f build/nifly/src/libnifly.a ] || { cmake -S deps/nifly -B build/nifly -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF >/dev/null; make -C build/nifly -j"$(nproc)" >/dev/null; }
  for t in mknif n2t dump; do g++ -std=c++20 -O1 -w -Ideps/nifly/include -Ideps/nifly/external tools/$t.cpp build/nifly/src/libnifly.a -o build/$t; done
}
art() {
  "$PY" art/svg.py; "$PY" art/sdf.py; "$PY" art/tex.py; (cd art && "../$PY" tex2.py 2>/dev/null || "$PY" tex2.py)
  "$PY" -W ignore art/bake.py | grep -v Baking || true; "$PY" art/skinmerge.py; "$PY" art/dds.py; "$PY" -W ignore art/export.py; "$PY" -W ignore art/verify_nif.py
  "$PY" art/dungeon.py; "$PY" -W ignore art/dbake.py >/dev/null; "$PY" -W ignore art/dexport.py tex; "$PY" art/audio.py
}
plugin() {
  # PAPYRUS = https://github.com/russo-2025/papyrus-compiler binary
  if [ -n "${PAPYRUS:-}" ]; then rm -f mod/scripts/*.pex; "$PAPYRUS" compile -nocache -h tools/papyrus-headers -i mod/source/scripts -o mod/scripts; fi
  [ -f build/dungeon.pkl ] || "$PY" art/dungeon.py >/dev/null
  "$PY" tools/esp.py; "$PY" tools/verify_esp.py; "$PY" tools/test.py | tail -1
}
package() { mkdir -p dist; v=$(cat VERSION); rm -f dist/HatMan.zip; (cd mod && zip -qr9 ../dist/HatMan.zip .); ls -la dist; echo "version $v"; }
case "${1:-all}" in all) deps; art; plugin; package;; plugin) deps; plugin;; package) package;; *) "$1";; esac
