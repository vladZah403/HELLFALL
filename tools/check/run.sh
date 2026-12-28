#!/usr/bin/env bash
# Everything that checks the game, one word each. From the project folder, in Git Bash:
#   bash tools/check/run.sh import              after new pictures, sounds or scripts
#   bash tools/check/run.sh checks              the levels and the rules, three processes side by side
#   bash tools/check/run.sh level plateau       builds it, compares, checks, pictures what changed; --bot: a bot plays it; "--at=x;z": this place too
#   bash tools/check/run.sh places              does everything in the levels stand where it can; --level=5: only there
#   bash tools/check/run.sh reasons             is everything where people would have put it
#   bash tools/check/run.sh openings            wide enough, a floor on both sides, nothing in the way; a name of a level: only there
#   bash tools/check/run.sh bots 111 432 ...    a bot plays them: level, skill 0-2, seed; "all" = every level and skill with 5 seeds
#   bash tools/check/run.sh smooth              do the monsters jerk: three fights in the arena, side by side
#   bash tools/check/run.sh pace 1 --gun=rifle  how evenly the pictures of a real fight come at 1080p
#   bash tools/check/run.sh light 2             how bright every room of a level is
#   bash tools/check/run.sh shots DIR --level=1 "--view=30;12;-90" --look=all --size=1920x1080
#   bash tools/check/run.sh film OUT.mp4 --level=2 --gun=shotgun --from=12 --seconds=10
#   bash tools/check/run.sh film OUT.mp4 --menu   the main menu: the mouse in all corners, a rest, a new game
#   bash tools/check/run.sh film OUT.mp4 --enemies   how the monsters move
#   bash tools/check/run.sh menu DIR            the menu in several windows, are there holes at the corners
#   bash tools/check/run.sh exe NAME            HEAD from a clean copy -> export/windows/NAME.exe, started once; the copy is deleted if all went well
# Logs are in $LOGS. Windows open off the screen and take no focus. Godot: $GODOT, or it is unpacked
# from the official zip in Downloads.
set -u
LOGS="${LOGS:-${TEMP:-/tmp}/hellfall}"
LOGS="${LOGS//\\//}"
mkdir -p "$LOGS"
if [ -z "${GODOT:-}" ]; then
	home="${LOCALAPPDATA//\\//}/Temp/godot-4.6.3"
	GODOT="$home/Godot_v4.6.3-stable_win64_console.exe"  # the console one starts the other, both are needed
	[ -x "$GODOT" ] || python -m zipfile -e "${USERPROFILE//\\//}/Downloads/Godot_v4.6.3-stable_win64.exe.zip" "$home" || exit 1
fi
export GODOT LOGS
NOISE='^Godot\|^Vulkan\|^$\|^D3D12\|^OpenGL\|leaked\|cleanup\|ObjectDB\|resources still\|clear (core'

window() {  # a real window that takes no focus; the file must not stay: an export would take it along
	[ -e override.cfg ] && { echo "override.cfg is there already"; exit 1; }
	trap 'rm -f override.cfg' EXIT
	printf '[display]\n\nwindow/size/no_focus=true\n' > override.cfg
}

play() {
	nice -n 10 timeout ${LONG:-280} "$GODOT" --headless --path . -s res://tools/check/play_check.gd -- --level=${1:0:1} --skill=${1:1:1} --seed=${1:2:1} --plus=${PLUS:-0} > "$LOGS/bot$1.txt" 2>&1
	line=$(grep -h 'play_check\|SCRIPT ERROR\|stands' "$LOGS/bot$1.txt" | cut -c1-330)
	echo "${line:-$1: no result, see $LOGS/bot$1.txt}"
}
export -f play

what="${1:-}"; [ $# -gt 0 ] && shift
case "$what" in
import)
	"$GODOT" --headless --path . --import 2>&1 | grep -i "error" | head -20
	python - <<'PY'  # the relief of a thing at half its size: nobody sees it, and the exe is 180 MB smaller
import glob
from PIL import Image
for f in glob.glob("assets/things/*_n.png"):
    wide, way = max(Image.open(f).size), f + ".import"
    try:
        s = open(way, encoding="utf-8", newline="").read()
    except FileNotFoundError:
        continue
    if wide >= 1024 and "process/size_limit=0" in s:
        open(way, "w", encoding="utf-8", newline="").write(s.replace("process/size_limit=0", "process/size_limit=%d" % (wide // 2)))
        print("half size:", f)
PY
	new=$(grep -L "compress/mode=2" assets/things/*.png.import assets/bodies/*.png.import)
	if [ -n "$new" ]; then  # the paint of the models: with mipmaps, and packed for the graphics card, a quarter of the memory
		printf '%s\n' "$new" | xargs sed -i 's/compress\/mode=0/compress\/mode=2/; s/high_quality=false/high_quality=true/; s/mipmaps\/generate=false/mipmaps\/generate=true/; s/detect_3d\/compress_to=1/detect_3d\/compress_to=0/'
		"$GODOT" --headless --path . --import 2>&1 | grep -i "error" | head -20
	fi
	;;
level)  # everything about one level, see level.py
	python -X utf8 tools/check/level.py "$@"
	;;
places)  # what stands in a wall or before a door, hangs or leans on nothing, round walls with a hole
	timeout 110 "$GODOT" --headless --path . -s res://tools/check/places.gd -- "$@" 2>&1 | grep "^  [a-z]*: \|^places:\|SCRIPT"
	;;
glare)  # where the picture is burnt out: run.sh glare 6
	"$GODOT" --path . --resolution 480x270 --position 4000,0 --disable-vsync -s res://tools/check/glare_check.gd -- ${1:+--level=$1} 2>&1 | grep "BLOWN\|SCRIPT"
	;;
reasons)  # backs to the walls, nothing strange, nothing in its neighbour
	python -X utf8 tools/check/reasons.py "$@"
	;;
openings)  # slits, openings into the air, things before them
	python -X utf8 tools/check/openings.py "$@"
	python -X utf8 tools/check/slits.py "$@"
	;;
pockets)  # places between things where the player could get stuck
	python -X utf8 tools/check/pockets.py
	;;
checks)
	part() {
		what=${1%[0-9]}
		local script=game_check; [ "$what" = part ] || script=${what}_check
		timeout ${LONG:-300} "$GODOT" --headless --path . -s res://tools/check/$script.gd -- --part=${1#$what} > "$LOGS/$1.txt" 2>&1
	}
	export -f part  # three at a time: eight ate the memory
	printf '%s\n' level2 level3 tiers1 part3 part1 part2 part4 part5 part6 part7 part8 level1 | xargs -P 3 -I{} bash -c 'part {}'
	for f in level1 level2 level3 tiers1 part1 part2 part3 part4 part5 part6 part7 part8; do echo "== $f"; grep -E 'FAIL|ERROR|error|_check:|at: ' "$LOGS/$f.txt" | head -12; done
	;;
bots)
	if [ "${1:-}" = all ]; then
		for seed in 1 2 3 4 5; do for skill in 0 1 2; do for level in 1 2 3 4 5; do echo "$level$skill$seed"; done; done; done
	else
		printf '%s\n' "$@"
	fi | xargs -P 5 -I{} bash -c 'play {}'
	;;
smooth)
	fight() { timeout 110 "$GODOT" --headless --path . -s res://tools/check/smooth_check.gd -- --seconds=25 --seed=$1 2>&1 | grep "thousand steps\|_check\|SCRIPT" | sed "s/^/$1 /"; }
	export -f fight
	printf '%s\n' 1 2 3 | xargs -P 3 -I{} bash -c 'fight {}'
	;;
pace)
	level=$1; shift; window
	timeout 150 "$GODOT" --path . --resolution 1920x1080 --position 4000,0 --disable-vsync -s res://tools/check/pace_check.gd -- --level=$level "$@" 2>&1 | grep -v "$NOISE"
	;;
light)
	level=$1; shift; window
	timeout 200 "$GODOT" --path . --resolution 480x270 --position 4000,0 --disable-vsync -s res://tools/check/light_check.gd -- --level=$level "$@" 2>&1 | grep -v "$NOISE"
	;;
shots)
	dir=$1; shift; window
	mkdir -p "$dir"
	nice -n 10 timeout 200 "$GODOT" --path . --resolution 640x360 --position 4000,0 -- --shots="$(cygpath -m "$(realpath "$dir")" 2>/dev/null || realpath "$dir")" "$@" 2>&1 | grep -v "$NOISE"
	ls "$dir"
	;;
entry)  # how a level begins: DIR LEVEL
	mkdir -p "$1"; window
	nice -n 10 timeout 200 "$GODOT" --path . --resolution 960x540 --position 4000,0 --fixed-fps 30 -s res://tools/check/entry_shots.gd -- "$(cygpath -m "$(realpath "$1")")" "$2" 2>&1 | grep -v "$NOISE"
	;;
menu)
	window; mkdir -p "$1"
	for size in ${SIZES:-1920x1080 1280x720 1024x768 2560x1080 800x600}; do
		timeout 120 "$GODOT" --path . --resolution 640x360 --position 4000,0 -s res://tools/check/menu_film.gd -- --size=$size --holes="$(cygpath -m "$(realpath "$1")")" 2>&1 | grep -v "$NOISE\|_free_rids"
	done
	;;
film)
	python tools/film.py "$GODOT" "$@"
	;;
exe)
	name=$1; here="$PWD"; id=$(git rev-parse --short HEAD)
	copy=$(mktemp -d "$LOGS/build_${id}_XXXX"); shots=$(mktemp -d "$LOGS/exe_${id}_XXXX")
	git archive HEAD | tar -x -C "$copy"  # nobody's loose files get into it
	[ -d assets/own ] && cp -r assets/own "$copy/assets/own"
	cp -r .godot "$copy/.godot"; mkdir -p "$copy/export/windows"
	cd "$copy" || exit 1
	timeout 600 "$GODOT" --headless --path . --import 2>&1 | grep -i "^error" | head -3
	timeout 900 "$GODOT" --headless --path . --export-release Windows 2>&1 | grep -i "error\|warn" | head -5
	cd export/windows || exit 1
	printf '[display]\n\nwindow/size/no_focus=true\n' > override.cfg
	nice -n 10 timeout ${LONG:-100} ./HELLFALL.exe --resolution 640x360 --position 4000,0 -- --shots="$(cygpath -m "$shots")" --level=1 --gun=pistol --size=1280x720 > "$shots/log.txt" 2>&1
	echo "it ended with $?, pictures: $(ls "$shots" | grep -c png), errors: $(grep -ci error "$shots/log.txt")"
	saved=; pictures=$(ls "$shots" | grep -c png)
	if cp HELLFALL.exe "$here/export/windows/$name.exe"; then saved=1
	elif [ -f HELLFALL.exe ]; then echo "it is running: the new one is beside it"; cp HELLFALL.exe "$here/export/windows/$name.new" && saved=1; fi
	cd "$here" || exit 1  # Windows does not delete the folder one stands in
	# the copy is 1-2 GB: it stays only when something went wrong and there is something to look at
	if [ -n "$saved" ] && [ "$pictures" -gt 0 ] && [ -n "$copy" ]; then rm -rf -- "$copy" || echo "could not delete all of $copy"
	else echo "something went wrong, the copy stays: $copy"; fi
	ls -la "$here/export/windows"
	;;
*)
	sed -n 2,20p "$0"
	;;
esac
