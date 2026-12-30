# BindTorchaudio

Find a TorchAudio version for the PyTorch in **this interpreter**. Checking
uses installed package metadata. It does not import torch, contact an index
or change packages.

[Version selection](bindtorchaudio.py) · [Package metadata](pyproject.toml) · [Tests](test_bindtorchaudio.py)

## Preview first

Run from this checkout with Python 3.8+. The first example also works on a
machine without PyTorch.

```sh
python -m bindtorchaudio --torch 2.0.1
python -m bindtorchaudio
python -m bindtorchaudio --check --json
```

The first command prints `torch 2.0.1 -> torchaudio==2.0.2`. The second
reports your installed pair. Use `--check` in CI for exit 0 on a match,
1 for missing or incompatible TorchAudio and 2 for missing PyTorch or an
unsupported version. Explicit `--torch` queries are previews only.

## Install in a virtual environment

Installing this helper builds a small wheel independently of PyTorch.
The previous setup script tried to import torch at build time, when the
target environment may be invisible. Installation of **TorchAudio** is
now an explicit second step.

```sh
python -m pip install .
python -m bindtorchaudio --install
python -c "import torch, torchaudio; print(torch.__version__, torchaudio.__version__)"
```

Use the same Python for all commands. `--install` skips an already matched
pair. Otherwise it asks pip for a binary TorchAudio wheel with `--no-deps`,
so it will not install or replace PyTorch. It can replace the installed
TorchAudio. If no wheel fits your OS, Python or accelerator, check the
[PyTorch wheel index for your build](https://pytorch.org/get-started/previous-versions/)
and configure pip accordingly. A version match alone does not test binary
loading or CUDA operation.

## Matching rules

| PyTorch | TorchAudio |
| --- | --- |
| 1.7.1 | 0.7.2 |
| 1.13.0 / 1.13.1 | 0.13.0 / 0.13.1 |
| 2.0.0 / 2.0.1 | 2.0.1 / 2.0.2 |
| Listed 2.1–2.10 releases | Same patch release, retaining local build tags such as `+cu121` |
| 2.11 and newer stable 2.x | 2.11.x, using the stable ABI |

See the [official compatibility matrix](https://docs.pytorch.org/audio/stable/installation.html),
[stable ABI release](https://pypi.org/project/torchaudio/2.11.1/) and
[withdrawn 2.0.0 wheel](https://pypi.org/project/torchaudio/2.0.0/).
The exact pairs in `bindtorchaudio.py` also cover earlier 1.x patches.
A historical version lookup does not guarantee that a wheel exists for
the Python running this tool. Nightlies, release candidates and unknown
pre-ABI patch versions are rejected. Use `python -m unittest -v` to run
the offline tests.

## Contributing
If you would like to contribute to `bindtorchaudio`, please create a new issue on the GitHub repository.

## License
bindtorchaudio is released under the MIT license.

## Notice
created with the help of chatgpt
