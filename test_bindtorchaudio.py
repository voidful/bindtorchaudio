import contextlib
from io import StringIO
import json
import sys
import unittest
from unittest.mock import patch

import bindtorchaudio as bind


class PairTests(unittest.TestCase):
    def test_patch_versions(self):
        for torch, audio in [
            ("1.7.1", "0.7.2"), ("1.9.0", "0.9.0"), ("1.10.2", "0.10.2"),
            ("1.13", "0.13.0"), ("2.0.0", "2.0.1"), ("2.0.1", "2.0.2"),
            ("2.1.0", "2.1.0"), ("2.10.0", "2.10.0"), ("2.5.1+cu121", "2.5.1+cu121"),
        ]:
            with self.subTest(torch=torch):
                self.assertEqual(bind.requirement(torch), "torchaudio==" + audio)

    def test_stable_abi(self):
        for version in ("2.11", "2.12.0", "2.16.0"):
            self.assertTrue(bind.compatible(version, "2.11.1"))
            self.assertFalse(bind.compatible(version, "2.10.0"))

    def test_invalid_versions(self):
        for version in ("1.13.10", "2.0.2", "2.8.0rc1", "2.7.0.dev20250101", "nightly", ""):
            with self.assertRaises(ValueError):
                bind.requirement(version)
        self.assertFalse(bind.compatible("2.5.1+cpu", "2.5.1+cu121"))

    def invoke(self, *args):
        with patch.object(sys, "argv", ["bindtorchaudio", *args]), \
                contextlib.redirect_stdout(StringIO()) as out:
            code = bind.main()
        return code, out.getvalue()

    @patch.object(bind, "installed", side_effect=AssertionError("metadata lookup"))
    @patch.object(bind.subprocess, "call", side_effect=AssertionError("pip called"))
    def test_explicit_preview(self, call, installed):
        code, text = self.invoke("--torch", "1.13.0", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(text)["requirement"], "torchaudio==0.13.0")

    @patch.object(bind.subprocess, "call", side_effect=AssertionError("pip called"))
    def test_check(self, call):
        with patch.object(bind, "installed", side_effect=["2.10.0", None, "2.10.0", "2.10.0"]):
            self.assertEqual(self.invoke("--check")[0], 1)
            self.assertEqual(self.invoke("--install")[0], 0)

    @patch.object(bind.subprocess, "call", return_value=0)
    def test_install_requests_only_audio(self, call):
        with patch.object(bind, "installed", side_effect=["2.0.1", None, "2.0.2"]):
            self.assertEqual(self.invoke("--install")[0], 0)
        call.assert_called_once_with([sys.executable, "-m", "pip", "install",
                                      "--only-binary=:all:", "--no-deps", "torchaudio==2.0.2"])

    @patch.object(bind.subprocess, "call", return_value=5)
    def test_failure_not_silenced(self, call):
        with patch.object(bind, "installed", side_effect=["2.0.1", None]), \
                contextlib.redirect_stderr(StringIO()):
            self.assertEqual(self.invoke("--install")[0], 5)


if __name__ == "__main__":
    unittest.main()
