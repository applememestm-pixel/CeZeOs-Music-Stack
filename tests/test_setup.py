import importlib.util
import os
from pathlib import Path
import socket
import stat
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("stack_setup", ROOT / "setup.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return str(s.getsockname()[1])


class SetupTest(unittest.TestCase):
    def test_private_init_and_portal(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            state = base / "state"
            music = base / "Музыка space"
            music.mkdir()
            n, a = free_port(), free_port()
            self.assertNotEqual(n, a)
            args = ["--state", str(state)]
            self.assertEqual(module.main(args + ["init", "--music", str(music),
                "--navidrome-port", n, "--audiomuse-port", a]), 0)
            env = state / "config.env"
            cfg = module.read_env(env)
            self.assertEqual(cfg["MUSIC_DIR"], str(music))
            self.assertEqual(stat.S_IMODE(env.stat().st_mode), 0o600)
            self.assertGreater(len(cfg["POSTGRES_PASSWORD"]), 30)
            old = env.read_bytes()
            self.assertEqual(module.main(args + ["init", "--music", str(music)]), 1)
            self.assertEqual(env.read_bytes(), old)
            self.assertEqual(module.main(args + ["portal"]), 0)
            page = (state / "portal.html").read_text()
            self.assertIn(f"http://127.0.0.1:{n}", page)
            self.assertIn(f"http://127.0.0.1:{a}", page)
            self.assertNotIn(cfg["POSTGRES_PASSWORD"], page)
            self.assertNotIn(str(music), page)
            os.chmod(env, 0o644)
            self.assertRaises(ValueError, module.read_env, env)

    def test_reject_unsafe_values(self):
        for value in ("abc\nNEW_KEY=x", "a'b", "a\\b", "a\x00"):
            with self.assertRaises(ValueError):
                module.quote(value)

    def test_reject_overlapping_data_and_music(self):
        with tempfile.TemporaryDirectory() as tmp:
            n, a = free_port(), free_port()
            self.assertEqual(module.main(["--state", str(Path(tmp) / "inside"),
                "init", "--music", tmp, "--navidrome-port", n, "--audiomuse-port", a]), 1)

    def test_reject_same_port(self):
        with tempfile.TemporaryDirectory() as tmp:
            n = free_port()
            self.assertEqual(module.main(["--state", str(Path(tmp) / "state"),
                "init", "--music", tmp, "--navidrome-port", n, "--audiomuse-port", n]), 1)


if __name__ == "__main__":
    unittest.main()
