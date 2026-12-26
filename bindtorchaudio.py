"""Plan a TorchAudio install using package metadata. No torch import is needed."""

import argparse
import json
from importlib import metadata
import re
import subprocess
import sys


# Include only released patch versions, including the pre-2.0 exceptions.
# See https://docs.pytorch.org/audio/stable/installation.html and PyPI Requires-Dist.
PAIRS = {
    "1.4.0": "0.4.0", "1.5.0": "0.5.0", "1.5.1": "0.5.1", "1.6.0": "0.6.0",
    "1.7.0": "0.7.0", "1.7.1": "0.7.2", "1.8.0": "0.8.0", "1.8.1": "0.8.1",
    "1.9.0": "0.9.0", "1.9.1": "0.9.1", "1.10.0": "0.10.0", "1.10.1": "0.10.1",
    "1.10.2": "0.10.2", "1.11.0": "0.11.0", "1.12.0": "0.12.0", "1.12.1": "0.12.1",
    "1.13.0": "0.13.0", "1.13.1": "0.13.1", "2.0.0": "2.0.1", "2.0.1": "2.0.2",
}
for release in ("2.1.0", "2.1.1", "2.1.2", "2.2.0", "2.2.1", "2.2.2", "2.3.0",
                "2.3.1", "2.4.0", "2.4.1", "2.5.0", "2.5.1", "2.6.0", "2.7.0",
                "2.7.1", "2.8.0", "2.9.0", "2.9.1", "2.10.0"):
    PAIRS[release] = release


def parse_version(value):
    match = re.fullmatch(r"(\d+)\.(\d+)(?:\.(\d+))?(?:\+([a-zA-Z0-9]+(?:[._-][a-zA-Z0-9]+)*))?", value)
    if not match:
        raise ValueError(f"Expected a stable release such as 2.0.1 or 2.5.1+cu121, got {value!r}")
    major, minor, patch, tag = match.groups()
    return (int(major), int(minor), int(patch or 0)), (tag or "").lower()


def requirement(torch_version):
    numbers, tag = parse_version(torch_version)
    if numbers[0] == 2 and numbers[1] >= 11:
        # The 2.11 stable ABI line also supports newer PyTorch 2.x.
        return "torchaudio>=2.11,<2.12"
    key = ".".join(map(str, numbers))
    if key not in PAIRS:
        raise ValueError(f"No verified TorchAudio pairing for torch {torch_version}. "
                         "Check https://docs.pytorch.org/audio/stable/installation.html")
    return "torchaudio==" + PAIRS[key] + ("+" + tag if tag else "")


def installed(name):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def compatible(torch_version, audio_version):
    if not audio_version:
        return False
    wanted = requirement(torch_version)
    try:
        numbers, tag = parse_version(audio_version)
    except ValueError:
        return False
    if "==" in wanted:
        target, target_tag = parse_version(wanted.split("==")[1])
        return numbers == target and tag == target_tag
    return numbers[:2] == (2, 11)


def plan(torch_version=None):
    explicit = torch_version is not None
    if not explicit:
        torch_version = installed("torch")
    if not torch_version:
        raise ValueError("No torch distribution in this interpreter. Install PyTorch first "
                         "or preview a version with --torch 2.0.1.")
    spec = requirement(torch_version)
    audio = None if explicit else installed("torchaudio")
    if explicit:
        status = "preview"
    elif compatible(torch_version, audio):
        status = "matched"
    else:
        status = "mismatch" if audio else "missing"
    return {"torch": torch_version, "requirement": spec, "installed": audio, "status": status}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--torch", help="Preview another stable torch version without inspecting this interpreter")
    parser.add_argument("--json", action="store_true", help="Print machine-readable version information")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--check", action="store_true", help="Exit 1 if TorchAudio is missing or mismatched")
    actions.add_argument("--install", action="store_true", help="Install a compatible wheel in this interpreter")
    args = parser.parse_args()
    if args.torch is not None and (args.install or args.check):
        parser.error("--torch is for previews only. Omit it to target the active interpreter.")
    if args.install and args.json:
        parser.error("Run --json separately to inspect the result of --install")
    try:
        result = plan(args.torch)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result))
    else:
        print(f"torch {result['torch']} -> {result['requirement']}")
        if result["status"] != "preview":
            print(f"TorchAudio {result['installed'] or 'not installed'} ({result['status']})")
        if not args.install:
            print("No packages changed. Version metadata only, binary loading is untested.")
    if result["status"] == "matched":
        return 0
    if args.install:
        command = [sys.executable, "-m", "pip", "install", "--only-binary=:all:",
                   "--no-deps", result["requirement"]]
        sys.stdout.flush()
        code = subprocess.call(command)
        if code:
            print("Check your Python, platform and PyTorch wheel index. No source install attempted.",
                  file=sys.stderr)
            return code
        if not compatible(result["torch"], installed("torchaudio")):
            parser.error("Installed metadata does not match the expected version or build tag. "
                         "Check your package index.")
        print("TorchAudio metadata matches. Verify that the binary loads in a new Python process.")
    return int(args.check)


if __name__ == "__main__":
    sys.exit(main())
