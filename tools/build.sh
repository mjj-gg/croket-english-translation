set -e
export PYTHONPATH=tools
cd "$(dirname "$0")/.."
ROM=${1:-rom.gba}
mkdir -p build
python3 tools/insert.py "$ROM" translation/script_index.json translation build/b0.gba
python3 tools/gfx/build_desc.py build/b0.gba build/b1.gba
python3 tools/gfx/hdr.py build/b1.gba build/b2.gba
python3 tools/gfx/cardtitle.py build/b2.gba build/b3.gba 710000
python3 tools/gfx/labels.py build/b3.gba build/b4.gba
python3 tools/gfx/modesprites.py build/b4.gba build/b5.gba
python3 tools/gfx/title.py build/b5.gba build/b6.gba
python3 tools/gfx/names.py build/b6.gba build/b7.gba
python3 tools/gfx/hud.py build/b7.gba build/b8.gba
python3 tools/gfx/banner.py build/b8.gba build/b9.gba
python3 tools/gfx/info.py build/b9.gba build/b10.gba
python3 tools/gfx/savemenu.py build/b10.gba build/b11.gba
python3 tools/gfx/link.py build/b11.gba build/b12.gba
python3 tools/gfx/vsmenu.py build/b12.gba build/b13.gba
python3 tools/gfx/vsintro.py build/b13.gba build/b14.gba
python3 tools/gfx/logo.py build/b14.gba build/final.gba
python3 tools/ips.py "$ROM" build/final.gba build/croket_en.ips
