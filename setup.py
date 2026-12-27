#!/usr/bin/env python3
"""Local-only setup; no Docker socket, cloud APIs, or credential collection."""
import argparse
import html
import os
from pathlib import Path
import re
import secrets
import socket
import stat
import subprocess
import sys
import webbrowser

ROOT = Path(__file__).resolve().parent
DEFAULT_STATE = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local" / "state"))) / "cezeos-music"
KEYS = ("MUSIC_DIR", "NAVIDROME_DATA_DIR", "LOCAL_UID", "LOCAL_GID", "TZ",
        "NAVIDROME_PORT", "AUDIOMUSE_PORT", "POSTGRES_PASSWORD")


def quote(value):
    value = str(value)
    # Single quoted Compose dotenv values are literal. Reject escapes and control
    # characters rather than allowing variable interpolation or new env keys.
    if any(c in value for c in ("'", "\n", "\r", "\x00", "\\")):
        raise ValueError("A path or setting contains unsupported characters.")
    return "'" + value + "'"


def private_file(path, content):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        if stat.S_IMODE(os.fstat(f.fileno()).st_mode) != 0o600:
            path.unlink()
            raise ValueError("Configuration needs a filesystem that honors owner-only permissions.")
        f.write(content)


def read_env(path):
    if not path.exists():
        raise ValueError("First run: python3 setup.py init --music /path/to/music")
    if stat.S_IMODE(path.stat().st_mode) != 0o600 or path.stat().st_uid != os.getuid():
        raise ValueError("Configuration must belong to you and have permissions 0600.")
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        if not sep or key not in KEYS or key in out:
            raise ValueError("Unexpected or duplicate .env field.")
        out[key] = value[1:-1] if value.startswith("'") and value.endswith("'") else value
    if set(out) != set(KEYS):
        raise ValueError("Incomplete .env; keep the existing database password.")
    return out


def port(s):
    n = int(s)
    if not 1024 <= n <= 65535:
        raise argparse.ArgumentTypeError("Port must be in 1024–65535.")
    return n


def assert_free_port(n):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", n))
        except OSError:
            raise ValueError(f"Port {n} is already in use; choose another port.") from None


def init(args):
    if args.env.exists():
        raise ValueError("Existing .env preserved. Do not regenerate its database password.")
    music = Path(args.music).expanduser().resolve(strict=True)
    if not music.is_dir() or not os.access(music, os.R_OK | os.X_OK):
        raise ValueError("Music directory must be readable.")
    if args.navidrome_port == args.audiomuse_port:
        raise ValueError("Choose two distinct ports.")
    assert_free_port(args.navidrome_port)
    assert_free_port(args.audiomuse_port)
    if not re.fullmatch(r"[A-Za-z0-9_+./-]{1,128}", args.timezone):
        raise ValueError("Invalid IANA timezone string.")
    if args.timezone.startswith(("/", ".")) or ".." in args.timezone:
        raise ValueError("Invalid IANA timezone string.")
    state = args.state.expanduser().resolve()
    data = state / "navidrome"
    if data == music or data.is_relative_to(music) or music.is_relative_to(data):
        raise ValueError("Data directory and music directory must not overlap.")
    if data.exists() and any(data.iterdir()):
        raise ValueError("Data directory already has files: use a new private directory.")
    settings = {
        "MUSIC_DIR": music,
        "NAVIDROME_DATA_DIR": data,
        "LOCAL_UID": os.getuid(),
        "LOCAL_GID": os.getgid(),
        "TZ": args.timezone,
        "NAVIDROME_PORT": args.navidrome_port,
        "AUDIOMUSE_PORT": args.audiomuse_port,
        "POSTGRES_PASSWORD": secrets.token_urlsafe(36),
    }
    values = "".join(f"{k}={quote(settings[k])}\n" for k in KEYS)
    args.state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if args.state.stat().st_uid != os.getuid() or stat.S_IMODE(args.state.stat().st_mode) & 0o077:
        raise ValueError("State directory needs owner-only permissions (0700). Choose a native filesystem.")
    data.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(data, 0o700)
    if stat.S_IMODE(data.stat().st_mode) != 0o700:
        raise ValueError("Navidrome data directory requires 0700 permissions.")
    args.env.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    private_file(args.env, values)
    print("Private configuration created. Music is mounted read-only.")


def compose(args, *extra):
    command = ["docker", "compose", "--project-name", args.project,
               "--env-file", str(args.env), "-f", str(ROOT / "compose.yaml"), *extra]
    environment = {k: v for k, v in os.environ.items() if k not in KEYS}
    subprocess.run(command, cwd=ROOT, env=environment, check=True)


def portal(args, open_browser=False):
    env = read_env(args.env)
    n = port(env["NAVIDROME_PORT"])
    a = port(env["AUDIOMUSE_PORT"])
    page = (ROOT / "docs" / "portal.html").read_text(encoding="utf-8")
    page = page.replace("__NAVIDROME_URL__", html.escape(f"http://127.0.0.1:{n}", quote=True))
    page = page.replace("__AUDIOMUSE_URL__", html.escape(f"http://127.0.0.1:{a}", quote=True))
    args.state.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = args.state / "portal.html"
    target.write_text(page, encoding="utf-8")
    print(target.as_uri())
    if open_browser:
        webbrowser.open(target.as_uri())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--env", type=Path, help="Private env file (default: state/config.env)")
    p.add_argument("--state", type=Path, default=DEFAULT_STATE)
    p.add_argument("--project", default="cezeos-music")
    s = p.add_subparsers(dest="action", required=True)
    i = s.add_parser("init")
    i.add_argument("--music", required=True)
    i.add_argument("--timezone", default="Etc/UTC")
    i.add_argument("--navidrome-port", type=port, default=4533)
    i.add_argument("--audiomuse-port", type=port, default=8000)
    s.add_parser("up").add_argument("--no-open", action="store_true")
    s.add_parser("status")
    s.add_parser("stop")
    s.add_parser("portal").add_argument("--open", action="store_true")
    args = p.parse_args(argv)
    args.state = args.state.expanduser().resolve()
    args.env = (args.env or args.state / "config.env").expanduser().resolve()
    if args.state.is_relative_to(ROOT) or args.env.is_relative_to(ROOT):
        p.error("Private configuration and state must live outside the source repository.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", args.project):
        p.error("Invalid Compose project name.")
    try:
        if args.action == "init":
            init(args)
        else:
            read_env(args.env)
            if args.action == "up":
                compose(args, "up", "-d", "--wait", "--wait-timeout", "180")
                portal(args, not args.no_open)
            elif args.action == "status":
                compose(args, "ps")
            elif args.action == "stop":
                compose(args, "stop")  # data retained
            else:
                portal(args, args.open)
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        print(f"Setup error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
