#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
patch="$root/patches/feishin-graphite.patch"
base=5c169aca8d550032c9aa6e8e2b9f624d03d42fec
dest="${1:-$root/build/feishin}"
[[ -s "$patch" ]] || { echo "Verified Feishin patch not present. See patches/README.md." >&2; exit 1; }
[[ ! -e "$dest" ]] || { echo "Choose a new build directory." >&2; exit 1; }
python3 - "$patch" "$root/patches/feishin-source-manifest.json" "$base" <<'PY'
import hashlib,json,pathlib,sys
p,m,b=sys.argv[1:]
m=json.loads(pathlib.Path(m).read_text())
assert m["base"]==b and m["pristine_apply_verified"]
assert hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==m["patch_sha256"]
PY
mkdir -p "$(dirname "$dest")"
git clone --no-checkout https://github.com/jeffvli/feishin.git "$dest"
git -C "$dest" checkout --detach "$base"
git -C "$dest" apply --binary --check "$patch"
git -C "$dest" apply --binary "$patch"
python3 - "$dest" "$root/patches/feishin-source-manifest.json" <<'PY'
import hashlib,json,pathlib,sys
dest=pathlib.Path(sys.argv[1]); m=json.loads(pathlib.Path(sys.argv[2]).read_text())
for path,expected in m["files"].items():
    assert hashlib.sha256((dest/path).read_bytes()).hexdigest()==expected,path
PY
cd "$dest"
# Node 26 tested locally. Use the exact package manager from upstream, not a floating version.
if command -v pnpm >/dev/null && [[ "$(pnpm --version)" = 11.5.2 ]]; then
  pn=(pnpm)
elif command -v corepack >/dev/null; then
  pn=(corepack pnpm@11.5.2)
else
  pn=(npm exec --yes --package=pnpm@11.5.2 -- pnpm)
fi
"${pn[@]}" install --frozen-lockfile
"${pn[@]}" run typecheck
node --test graphite-tests/navidrome-placeholder.test.mjs graphite-tests/resolve-wave-songs.test.mjs graphite-tests/wave-diversity.test.mjs graphite-tests/player-art-palette.test.mjs
esbuild="$(find node_modules/.pnpm -path '*/node_modules/esbuild/bin/esbuild' -type f -print -quit)"
[[ -x "$esbuild" ]] || { echo "esbuild from frozen dependency lock not found." >&2; exit 1; }
fixture_bundle="$(mktemp /tmp/cezeos-feishin-discovery-XXXXXXXX.cjs)"
trap 'rm -f -- "$fixture_bundle"' EXIT
"$esbuild" qa/discovery/test.mjs --bundle --platform=node --format=cjs --outfile="$fixture_bundle"
node --test "$fixture_bundle"
"$esbuild" graphite-tests/lyrics-gap.test.mjs --bundle --platform=node --format=cjs --tsconfig=tsconfig.web.json --outfile="$fixture_bundle"
node --test "$fixture_bundle"
"${pn[@]}" run build:electron
echo "Compiled Feishin. To produce a non-publishing Linux build artifact, use pnpm run package:linux:pr."
