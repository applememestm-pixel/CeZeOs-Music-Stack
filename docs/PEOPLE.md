# Roadmap: «Люди» / People — opt-in only

This is **not implemented** in the current release. A collaborative music server can optionally let listeners discover what their chosen friends are currently playing, but existing Navidrome “Now Playing” endpoints or server user objects must not be assumed to enforce the privacy policy we want. Do not build this by displaying all available accounts or playback data from the client.

## Design

- Define separate server-side user preference `share_now_playing`, disabled by default. A user's own analytics and Wave history stay private independently of this preference.
- Each listener chooses whether to be discoverable and which trusted recipients may see current playback. A default-deny authorization check belongs in the server endpoint, not a frontend toggle alone. Admin access does not silently imply consent to share with ordinary listeners.
- Keep only minimal transient presence: currently playing track ID and optional started-at/freshness timestamp. Expire promptly after pause, stop, disconnect, revocation or TTL; no aggregate history, precise location, device identifiers or online profiling.
- Requesting account identity comes from the authenticated session, never from arbitrary user IDs supplied by a client. Scope queries to that server and permitted audience; verify permission on each request and purge caches after revoke. Return only public-to-requester metadata and permitted local links. Do not send personal listening behavior to external metadata providers.
- UI: explicit off/on choice before any data becomes visible, clear visibility indicator and audience, instant disable/unshare, hide blocked/deleted users, independent controls for discoverability and sharing. No automatic historical publication.
- Test account isolation, explicit opt-in/out, audience changes, reconnect/expiry, blocked/deleted users, forged identifiers, role boundaries, revoke mid-request and no external traffic containing user behavior. Do not rely on direct third-party “Now Playing” privacy without verifying the actual authorization semantics.

If the relevant Navidrome server implementation has no suitable permission primitive, add a minimal reviewed server-side extension or dedicated authenticated companion service; leave People disabled until it's tested. Remote access still requires private HTTPS, permission review and no public Docker socket/database.
