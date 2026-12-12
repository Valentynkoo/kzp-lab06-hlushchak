import os
import subprocess
import sys
import tomllib
from pathlib import Path

import kzp_lab06

ROOT = Path(__file__).resolve().parents[1]


def test_version_matches_pyproject() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert kzp_lab06.__version__ == project["project"]["version"]


def test_importing_modules_has_no_side_effects(tmp_path: Path) -> None:
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    code = "import kzp_lab06, kzp_lab06.cli, kzp_lab06.loader, kzp_lab06.reporting"

    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env=env,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""
    assert list(tmp_path.iterdir()) == []


def test_public_api_is_exported() -> None:
    for name in kzp_lab06.__all__:
        assert hasattr(kzp_lab06, name)
