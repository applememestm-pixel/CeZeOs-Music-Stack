# Upstream and distribution obligations

CeZeOs Music Stack is an integration of separate software components. No claim of upstream ownership. The exact versions tested here:

| Component | Reference | License |
|---|---|---|
| Feishin 1.17.0 | [source tag](https://github.com/jeffvli/feishin/tree/v1.17.0), commit `5c169aca8d550032c9aa6e8e2b9f624d03d42fec` | GPL-3.0, [copy](../licenses/GPL-3.0.txt) |
| Navidrome 0.64.1 | [source tag](https://github.com/navidrome/navidrome/tree/v0.64.1), image `deluan/navidrome@sha256:df22d661b8d0322c33754d999b567150df9e131a47ae53be71fed0154bf8cef5` | GPL-3.0 |
| AudioMuse-AI 3.8.4 | [source tag](https://github.com/NeptuneHub/AudioMuse-AI/tree/v3.8.4), image `ghcr.io/neptunehub/audiomuse-ai@sha256:9ce29743af45b22aff014ded340adf2cb81ea6c0fb47666185fbbd88bb0e192c` | AGPL-3.0, [copy](../licenses/AGPL-3.0.txt) |
| PostgreSQL 15 Alpine | [upstream](https://www.postgresql.org/), image `postgres@sha256:5431b29c59f807043386076eca4cada025b77cf0a4210578a98ec39f833ad9d9` | [PostgreSQL License](https://www.postgresql.org/about/licence/) |

Upstream container images are referenced by digest, not repackaged. The composition, local wizard, build/export and testing scripts and original docs are integration material licensed under GNU GPL v3 ([copy](../LICENSE)); the Feishin client patch is GPL-3.0-compatible with its upstream. Separately identified upstream works and notices retain their existing licenses. This source-only package provides the pinned upstream commit, exact source patch, build instructions and attribution. If a binary is distributed later, the distributor must also provide the complete corresponding source under GPL v3 (including necessary build/install scripts, notices and license) by an applicable GPL-compliant method; patch-only is not a substitute for complete source availability where that is required. A Navidrome placeholder test fixture originates from GPL Navidrome and remains subject to that license; no personal album art or songs may be included. If the AudioMuse server is modified in future, distribute the corresponding AGPL source and make network-accessible source available when required. Check third-party dependency/model licenses separately before shipping any assembled binary. No additional license for trademarks or protected audio is implied.

No actual Navidrome or AudioMuse user DB, password, API token, listening history, personal data, audio, or image library belongs in the repository. Only synthetic/test or explicitly redistributable fixtures may appear. This is not legal advice; the release maintainer should check obligations against the actual files distributed.
