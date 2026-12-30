# QA — 2026-12-27, Linux amd64

Isolated Compose project `cezeos-music-qa`, empty synthetic music directory and private temporary state, localhost ports 14533/18000. The official pinned images were already present; no pull was necessary. No live instance modified.

- Compose config validation: PASS.
- Generated private 0600 env; no password output.
- All four container health checks healthy: Navidrome, PostgreSQL, AudioMuse Flask, worker.
- HTTP Navidrome ping 200 and AudioMuse health 200; first-run setup HTTP 200.
- Read-only music mount verified from actual Docker mount flags.
- PostgreSQL internal-only network, PostgreSQL/worker no published ports. Both web endpoints published on 127.0.0.1 only.
- Fresh synthetic Navidrome admin creation 200 through upstream official route; authenticated Subsonic ping 200 (token/salt).
- AudioMuse authenticated internal probe of `http://navidrome:4533` returned true.
- Official AudioMuse first-admin setup save 200 (workers restarting, advisory status partial); subsequent authenticated registry listed Navidrome. Unauthenticated cron route refused 401 after setup.
- Restart of the isolated Navidrome and AudioMuse web: all containers healthy again; auth gate persisted.
- Initial portal generated correct alternate-port links. No personal music, live DB or credentials involved.

Not yet claimed: a full fresh-machine download, actual acoustic scan of audio, per-user recommendation quality, browser real-account connection to Feishin, Linux/ARM or Windows/macOS compatibility, public TLS deployment. Feishin source patch now included; final real-user authentication still belongs to the client test workstream. The isolated setup test deliberately did not run analysis on the production catalogue.
- Setup unit tests (4): private config and no regeneration, no sensitive values in portal, unsafe dotenv values and duplicate ports rejected, overlapping music/data directories rejected.
- Isolated test containers, named volumes and temporary synthetic state removed; live Navidrome and AudioMuse containers remained up.

Run repeatable tests: `python3 -m unittest discover -s tests` and (with pinned images already available) `bash tests/compose-smoke.sh`. The latter uses a fresh random project and ports, creates only synthetic test credentials, removes only its own containers/volumes, and never uses production data.

- Re-ran the checked-in `tests/compose-smoke.sh` unchanged with random project `cezeos-music-qa-x3bjfni8` and disposable localhost ports; exit 0. Cleanup verified zero test containers and zero test volumes.

## Integrated Feishin source

- 49 source / redistributable fixture files exported from frozen Wave + Discovery checkout. Exact SHA-256 manifest, pristine upstream binary patch apply and resulting file hashes passed.
- Both TS targets, Electron Vite production build, actual renderer two-account ranking/filtering/link-out and no external playback, actual Wave queue playback of synthetic local provider data, account guard, Wave IPC synthetic auth/task gates and graphite carousel passed in the QA workstreams. Full fresh dependency download/package not rerun in this separate scaffold; see patch README. Real user account remains pending explicit login.

- Actual exported patch applied to a clean upstream archive; dependency cache reused without network. Six Graphite tests + three Wave queue resolver tests + five Discovery and four Wave diversity tests passed (18/18), using the patched files from the clean archive. Temporary test source removed.

- Final local diversity candidate runtime main, preload and renderer entry hashes verified against its recorded QA evidence. The final source patch SHA-256 is 113f2b695d9f6c74fc98de710f0bc8454719c4fe7392b435b2d1a6cae7ab3b84. No production credentials, music, database or runtime copied into this bundle.

- Diversity regression: actual native synthetic audio played in the expected order; partial mappings retained 2/3 valid tracks, all-missing preserved previous queue, authenticated local CLAP/artist operations passed. Three actual renderer personal refreshes returned 40 records / 12 artists with dominant band capped at 4; overlaps with prior refresh were 0 and 4. Separate renderer browser test scoped seed and recent-ID state to the current account. No user history, credentials or actual music are included in bundle.

- Final source refresh: 75 files, pinned upstream pristine apply and hashes passed; patch SHA-256 `413b86789c748a1c307261bdedb5ca8600311005b93c82c0efe05f4f72a15ca6`. The portable regression suite now adds two palette tests (15 core tests plus five earlier Discovery tests).
- Actual native isolated synthetic PCM playback, selected eighth Wave row immediately plays its ID, ninth preloads, route revisit preserves same-account mix/library, exact blue placeholder converted to Graphite SVG in expanded sidebar, and vinyl mode toggles/pause/resume/reduced motion verified. Actual original synthetic multicolor art returned a muted album palette; independent Chromium verified 14s movement, freeze/resume and reduced motion, lyrics gradient/real timestamp gaps/seek.
- Actual renderer regression verified nested folder navigation, neutral glyph, account-scoped discoveries, legacy stock accent migration to sage and a deliberate custom red accent retained. The lyric settings dialog's frame rendering was not verified in the isolated native compositor; its controls share the canonical Mantine theme token. No private media, passwords, runtime or machine paths are in the patch.

- Final Wave rotation source refresh: pinned 75-file patch pristine apply and SHA-256 hash verified. Secure random weighted artist sampling, real acoustic rank retention, optional rotating artist cohorts, bounded per-account opening artist cooldown, and square cover. Controlled 20-wave fixture: 13 distinct opening artists, three waves without the dominant band; six Wave unit tests pass. Native isolated fixture verified actual stream, 82×82 hero wrapper, three refreshes with no consecutive opening repeat, eighth track immediate playback and ninth preload. Offline test using read-only local account's existing acoustic index and metadata: 20 unique full mixes, 19 distinct opening artists, no consecutive repeat; no private metadata persisted/exported. Results validate local reranking of actual acoustic neighborhoods, not a replay of the authenticated API.

- Re-applied the final 75-file real-wave patch to a freshly extracted pinned upstream archive; all 17 core fixture tests and five Discovery tests completed (22/22), using the existing frozen dependency cache without new downloads. Four integration setup unit tests passed (4/4). The actual renderer verified two separate bounded local recency scopes and preserved custom accent. This source pre-release does not contain a packaged binary; fresh-machine installation remains unverified.

- Final 83-file source patch with timed interlude ring and clean lyrics controls: pristine apply & exact file hashes PASS. Clean upstream archive test run 17 core + 5 Discovery + 3 lyric gap tests (25/25), and earlier 4/4 setup integration tests. Isolated Chromium actual engine/CSS: 32px ring visible, correct bounded 0→50% initial rest, pause unchanged, explicit rest seek 25→75%, rich gap correct, hover no timing change, plain long lines not guessed; source verified no inline offset controls and draft-only correction until confirmation. The final offset controls were not manually exercised on a physical desktop; no user media or lyrics are included.


## 2026-12-30 cumulative source checkpoint

This latest evidence supersedes older patch counts/hashes above (retained as historical QA). The 103-file source patch was applied and hash-checked against a freshly extracted pinned upstream archive. Cached frozen dependencies were reused; 32/32 portable tests, 4/4 setup tests, both TS targets and an independent Electron Vite production build completed. 287 outputs matched byte-for-byte, including the runtime entry bundles; the remaining 35 differences were solely source maps, with identical output filenames.

The newly compiled outputs also passed isolated, network-disabled tests via the actual Electron entrypoint using mock Navidrome and AudioMuse services. No actual personal track was played.

- Wave: authenticated song detail resolution and synthetic stream playback, partial IDs skip, all-missing preserves existing queue; local CLAP and artist operations; three real renderer personal refreshes balanced artist pools and applied seed/recent avoidance.
- Player: one circular vinyl centered at x=960, 440×440; no sleeve; no blur layer with backdrop off; app-local software gain changed while media volume remained unity; host master volume unchanged. Centered interlude marker and real lyric glyphs aligned, 46px marker and ~30px gap at 38px font.
- Artwork: native artist and album modals requested 1600px source; 1600×1000 displayed at 1533×958, while 120×80 stayed 120×80 (no forced upscaling).
- Chromium: explicit parallel/backing cues, album-based palette and cue clock, long/short-rest suppression and mobile/desktop centered interlude geometry, sequential fill across three wrapped rows with stable horizontal glyph positions.

The runtime candidate's saved 323-file checksum manifest verified independently. [Latest evidence](../patches/runtime-evidence.json) records entry hashes. No installed application or production server was changed by this verification; runtime binaries, local logs and private media are not included in GitHub.
