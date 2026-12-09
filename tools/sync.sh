#!/usr/bin/env bash
# Mirror python/2026 from ~/code/advent-of-code into this repo's days/NN/manual layout, then commit and push.
#
# Usage: tools/sync.sh [source-sha]    (default: master of the source repo)
# Runs automatically via tools/pre-push, symlinked into the source repo's .git/hooks/pre-push.
#
# Mapping (only committed *.py files, never input/):
#   python/2026/dayN.py  -> days/NN/manual/src/dayN.py  (+ solution.json pointing at shared util)
#   python/2026/util.py  -> shared/manual/util.py
set -euo pipefail

SRC=${SRC:-$HOME/code/advent-of-code}
DST=$(cd "$(dirname "$0")/.." && pwd)
SHA=${1:-master}

main() {
    if [ "$(date +%Y)" -ge 2027 ]; then echo "aoc-2026 sync: 2026 is over, skipping"; exit 0; fi
    stage=$(mktemp -d)
    trap 'rm -rf "$stage"' EXIT
    build_stage "$stage"
    # excluded files are kept in DST, everything else mirrors the stage (incl. deletes)
    rsync -a --delete --exclude=README.md --exclude=.gitkeep --exclude=tests/ --exclude=agent/ "$stage/days/" "$DST/days/"
    rsync -a --delete --exclude=.gitkeep "$stage/shared/manual/" "$DST/shared/manual/"
    commit_and_push
}

build_stage() {
    local stage=$1 f n d
    git -C "$SRC" archive "$SHA" python/2026 | tar -x -C "$stage"
    mkdir -p "$stage/days" "$stage/shared/manual"
    cp "$stage/python/2026/util.py" "$stage/shared/manual/"
    for f in "$stage"/python/2026/day*.py; do
        n=$(basename "$f" .py)
        n=${n#day}
        [[ $n =~ ^[0-9]+$ ]] || continue
        d="$stage/days/$(printf %02d "$((10#$n))")/manual"
        mkdir -p "$d/src"
        cp "$f" "$d/src/"
        echo '{"shared_paths": ["shared/manual/util.py"]}' > "$d/solution.json"
    done
}

commit_and_push() {
    cd "$DST"
    git add -A days shared
    if git diff --cached --quiet -- days shared; then
        echo "aoc-2026 sync: no changes"
        return
    fi
    git commit -q -m "$(git -C "$SRC" log -1 --format=%B "$SHA")" -- days shared
    git push -q
    echo "aoc-2026 sync: pushed $(git rev-parse --short HEAD)"
}

main "$@"
