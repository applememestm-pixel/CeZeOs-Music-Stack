"""Authenticates only disposable Compose fixtures, never a user's real server."""
import hashlib
import http.cookiejar
import json
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


def main():
    nav_port, muse_port = (int(x) for x in sys.argv[1:])
    if any(n < 1024 or n > 65535 for n in (nav_port, muse_port)) or nav_port in (4533, 8000) or muse_port in (4533, 8000):
        raise ValueError("Use isolated test ports.")
    nav, muse = f"http://127.0.0.1:{nav_port}", f"http://127.0.0.1:{muse_port}"
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def req(base, route, payload=None):
        headers = {"Content-Type": "application/json", "X-Requested-With": "XMLHttpRequest"}
        body = json.dumps(payload).encode() if payload is not None else None
        try:
            with opener.open(urllib.request.Request(base + route, data=body, headers=headers), timeout=30) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, {}

    # Refuse to run on a previously initialized service.
    code, initial = req(muse, "/api/setup")
    assert code == 200 and initial.get("has_admin_user") is False, "Test AudioMuse must be fresh"
    np, ap = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    nu, au = "fixture_admin", "fixture_operator"
    code, _ = req(nav, "/auth/createAdmin", {"username": nu, "password": np})
    assert code in (200, 201), "Navidrome fresh setup failed"
    print("Navidrome fresh admin creation:", code)
    salt = secrets.token_hex(8)
    params = urllib.parse.urlencode({
        "u": nu, "t": hashlib.md5((np + salt).encode()).hexdigest(), "s": salt,
        "v": "1.16.1", "c": "cezeos-qa", "f": "json",
    })
    code, v = req(nav, "/rest/ping.view?" + params)
    assert v["subsonic-response"]["status"] == "ok"
    print("Authenticated Subsonic ping:", code)
    code, v = req(muse, "/api/servers/test", {
        "server_type": "navidrome",
        "creds": {"url": "http://navidrome:4533", "user": nu, "password": np},
    })
    assert code == 200 and v.get("ok") is True
    print("AudioMuse authenticated internal probe:", code)
    code, v = req(muse, "/api/setup", {"config": {
        "AUTH_ENABLED": True, "AUDIOMUSE_USER": au, "AUDIOMUSE_PASSWORD": ap,
        "MEDIASERVER_TYPE": "navidrome", "NAVIDROME_URL": "http://navidrome:4533",
        "NAVIDROME_USER": nu, "NAVIDROME_PASSWORD": np, "AI_MODEL_PROVIDER": "NONE",
    }})
    assert code == 200
    print("Official AudioMuse setup save:", code, v.get("status"))
    for _ in range(30):
        try:
            code, _ = req(muse, "/api/health")
            if code == 200:
                code, _ = req(muse, "/auth", {"user": au, "password": ap})
                if code == 200:
                    break
        except (OSError, ValueError):
            pass
        time.sleep(2)
    else:
        raise RuntimeError("AudioMuse auth after setup timed out")
    code, v = req(muse, "/api/servers")
    assert code == 200 and any(s.get("server_type") == "navidrome" for s in v.get("servers", []))
    print("Authenticated AudioMuse registry: Navidrome present")
    try:
        urllib.request.build_opener().open(muse + "/api/cron", timeout=10)
    except urllib.error.HTTPError as e:
        assert e.code == 401
        print("Unauthenticated cron after setup:", e.code)
    else:
        raise AssertionError("Unexpected anonymous cron access")


if __name__ == "__main__":
    main()
