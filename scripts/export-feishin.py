#!/usr/bin/env python3
"""Export a reviewed frozen Feishin source tree, not user settings or runtime files."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

BASE = "5c169aca8d550032c9aa6e8e2b9f624d03d42fec"
ROOT = Path(__file__).resolve().parent.parent
EXPLICIT_NEW = {
    "src/main/features/core/audiomuse/index.ts",
    "src/main/features/core/discovery/index.ts",
    "src/main/features/core/discovery/sources.ts",
    "src/preload/audiomuse.ts",
    "src/preload/discovery.ts",
    "src/renderer/features/audiomuse/audiomuse-route.module.css",
    "src/renderer/features/audiomuse/audiomuse-route.tsx",
    "src/renderer/features/audiomuse/wave-seeds.ts",
    "src/renderer/features/discovery/discovery-panel.module.css",
    "src/renderer/features/discovery/discovery-panel.tsx",
    "src/renderer/features/discovery/local.ts",
    "src/shared/components/image/use-graphite-artwork-url.ts",
    "src/shared/discovery/model.ts",
    "src/shared/discovery/wave-diversity.ts",
    "src/renderer/features/player/resolve-song-ids.ts",
    "src/renderer/features/player/components/player-art-palette.ts",
    "src/renderer/features/player/components/use-player-art-palette.ts",
    "src/main/features/core/lyrics/dms-local-voices.ts",
    "src/renderer/features/lyrics/api/dms-wavy-progress.ts",
    "src/renderer/features/lyrics/api/voice-colors.ts",
    "src/renderer/features/lyrics/api/wrapped-text-sweep.ts",
    "graphite-tests/dms-voice-cues.test.cjs",
    "src/renderer/features/player/components/vinyl-artwork.tsx",
    "src/renderer/features/player/components/vinyl-artwork.module.css",
    "graphite-tests/resolve-wave-songs.test.mjs",
    "graphite-tests/wave-diversity.test.mjs",
    "graphite-tests/player-art-palette.test.mjs",
    "graphite-tests/lyrics-gap.test.mjs",
    "qa/discovery/test.mjs",
}
GRAPHITE_TRACKED = {
    "GRAPHITE_PATCH.md",
    "graphite-tests/cezeos-graphite.json",
    "graphite-tests/fixtures/navidrome-0.64.1-album-placeholder.webp",
    "graphite-tests/fixtures/original-cover-same-length.webp",
    "graphite-tests/navidrome-placeholder.test.mjs",
    "graphite-tests/neutral-album.png",
    "graphite-tests/neutral-album.svg",
    "graphite-tests/placeholder-preview.png",
}


def run(source, *args, codes=(0,)):
    p = subprocess.run(args, cwd=source, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode not in codes:
        raise RuntimeError(f"{args[0]} failed (code {p.returncode})")
    return p.stdout


def names(data):
    return set(data.decode("utf-8").strip("\0").split("\0")) - {""}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--confirm-frozen", action="store_true", required=True,
                   help="Use only after final UI/build QA and no agent still editing source.")
    args = p.parse_args()
    source = args.source.resolve()
    tracked = names(run(source, "git", "diff", "--name-only", "-z", BASE))
    permitted = {x for x in tracked if x.startswith("src/") or x in GRAPHITE_TRACKED}
    unexpected = tracked - permitted
    if unexpected:
        raise RuntimeError("Unexpected tracked changes (review deliberately): " + ", ".join(sorted(unexpected)))
    new = names(run(source, "git", "ls-files", "--others", "--exclude-standard", "-z", "--", "src", "qa/discovery/test.mjs", "graphite-tests/resolve-wave-songs.test.mjs", "graphite-tests/wave-diversity.test.mjs", "graphite-tests/player-art-palette.test.mjs", "graphite-tests/lyrics-gap.test.mjs", "graphite-tests/dms-voice-cues.test.cjs"))
    if new != EXPLICIT_NEW:
        raise RuntimeError("Changed source allowlist; review missing/new files: " + ", ".join(sorted(new ^ EXPLICIT_NEW)))
    paths = sorted(permitted | new)
    file_hashes = {}
    for path in paths:
        f = source / path
        if not f.is_file() or f.is_symlink():
            raise RuntimeError("Unexpected source entry: " + path)
        data = f.read_bytes()
        file_hashes[path] = sha(data)
        if f.suffix in (".ts", ".tsx", ".css", ".md", ".mjs", ".cjs", ".json"):
            # Reject host-specific paths or likely keys; ordinary placeholder strings allowed.
            text = data.decode("utf-8")
            if re.search(r"(?<![\w/])(?:/mnt/[^\s\x27\x22]+/[^\s\x27\x22]+|/home/[^\s/\x27\x22]+/|/run/media/[^\s/\x27\x22]+/)|BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY", text):
                raise RuntimeError("Host-specific or credential-looking source: " + path)
    patch = run(source, "git", "diff", "--binary", "--full-index", BASE, "--", *sorted(permitted))
    for path in sorted(new):
        patch += run(source, "git", "diff", "--no-index", "--binary", "--full-index", "--", "/dev/null", path, codes=(0,1))
    # Verify application to a pristine upstream archive and hashes of every changed file.
    with tempfile.TemporaryDirectory(prefix="cezeos-feishin-export-") as tmp:
        target = Path(tmp)
        archive = run(source, "git", "archive", "--format=tar", BASE)
        (target / "source.tar").write_bytes(archive)
        with tarfile.open(target / "source.tar") as tf:
            tf.extractall(target, filter="data")
        (target / "check.patch").write_bytes(patch)
        run(target, "git", "apply", "--binary", "--check", "check.patch")
        run(target, "git", "apply", "--binary", "check.patch")
        for path, expected in file_hashes.items():
            if sha((target / path).read_bytes()) != expected:
                raise RuntimeError("Source hash mismatch after applying patch: " + path)
    # Detect a concurrent writer between initial hash and export completion.
    for path, expected in file_hashes.items():
        if sha((source / path).read_bytes()) != expected:
            raise RuntimeError("Source changed during export: " + path)
    target = ROOT / "patches" / "feishin-graphite.patch"
    target.write_bytes(patch)
    (target.parent / "feishin-source-manifest.json").write_text(json.dumps({
        "upstream": "https://github.com/jeffvli/feishin.git",
        "base": BASE,
        "patch_sha256": sha(patch),
        "files": file_hashes,
        "pristine_apply_verified": True,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"{len(file_hashes)} source and redistributable fixture files; pristine apply/hash gate PASS; patch sha256 {sha(patch)}")


if __name__ == "__main__":
    main()
