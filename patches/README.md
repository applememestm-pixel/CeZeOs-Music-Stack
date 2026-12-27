# Feishin Graphite — unified Wave + Discovery source candidate

Upstream: `https://github.com/jeffvli/feishin.git`, pinned commit `5c169aca8d550032c9aa6e8e2b9f624d03d42fec`.

The reviewed frozen candidate combines the previous exact Navidrome placeholder fix, AudioMuse integration, dark Graphite hero, swipe navigation, local-personalized Discovery metadata UI, and the final Wave player with readable charcoal/green login fields, animated modes, account guard, real queue resolution, and personal Wave diversity. Unified patch: [feishin-graphite.patch](feishin-graphite.patch); [source SHA-256 manifest](feishin-source-manifest.json).

- Patch SHA-256: `72c4d7ea63e0bfdbc5fe9723b3aca965cbb35448962156bbf5f1a0fbec5f71df`.
- 83 source and redistributable fixture files; pristine upstream archive `git apply --binary --check`, actual apply and every resulting file hash verified.
- Both TypeScript targets and Electron Vite production build passed in the frozen project. Graphite tests, actual Chromium Wave/Discovery fixture tests and native authenticated IPC fixture tests were reported by the respective QA agents. Discovery used public RSS / ListenBrainz metadata with local ranking; account histories were not transmitted. Real-user AudioMuse login is still required.
- The source patch excludes app runtimes, dependency caches, user profiles, private screenshots, machine-specific browser harnesses and local build logs. It retains only generic source, GPL redistributable test assets and portable unit regression tests.

Build from the pinned upstream source with `scripts/build-feishin.sh`. For a Linux artifact, run the upstream non-publishing `pnpm run package:linux:pr` in the resulting source tree. The release maintainer must verify the artifact/checksum and own API contact reference before publication. No upstream binaries or protected music are stored here.

Unit regression reproduction: six Graphite, three ordered Wave queue resolver and five Discovery and six Wave diversity tests, two palette tests and three explicit lyric-gap tests passed (25/25) directly from a clean upstream archive patched with this exported file (existing lockfile dependency cache reused; no fresh download).

The separately staged, verified local diversity artifact was checked against the QA agent report; the installed main, preload and renderer entry SHA-256 values match [runtime evidence](runtime-evidence.json). Runtime files themselves are deliberately not included. This is a pre-release source package. Fresh-machine dependency/artifact verification remains pending; no binary distribution is offered.

The final update adds optional vinyl playback presentation, Wave row playback and same-account route continuity, local-art pastel lyrics/real-timestamp interludes, Graphite sidebar/folder styles, and canonical selected-theme accent with legacy stock-blue migration. Existing user media and playback data are not part of this export.

Wave refresh now uses cryptographically randomized, acoustic-rank-weighted artist ballots and a rotating eligible artist cohort, with locally bounded account-scoped recent IDs and opening artists. No accounts or private music are included.

Lyrics display now uses a small album-themed progress ring computed from actual timed interludes, not an arbitrary loading animation. Offset correction is deliberate in Settings; export/search/clear actions are grouped in a contextual menu.
