"""Verify configuration precedence and the real command-line entry point."""

import os
from pathlib import Path
import subprocess
import sys

import pytest
from pydantic import ValidationError

from app.core.config import Settings

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    """Keep developer environment settings from changing test expectations."""
    for key in ("APP_NAME", "APP_ENV", "LOG_LEVEL"):
        monkeypatch.delenv(key, raising=False)


def test_default_settings():
    settings = Settings(_env_file=None)
    assert settings.app_name == "AI Data Analyst Agent"
    assert settings.app_env == "development"
    assert settings.log_level == "INFO"


def test_environment_overrides_dotenv(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("APP_NAME=File App\nAPP_ENV=testing\nLOG_LEVEL=DEBUG\n", encoding="utf-8")
    monkeypatch.setenv("APP_NAME", "Environment App")
    settings = Settings(_env_file=env_file)
    assert settings.app_name == "Environment App"
    assert settings.app_env == "testing"
    assert settings.log_level == "DEBUG"


@pytest.mark.parametrize("overrides", [{"log_level": "INVALID"}, {"app_env": "typo"}, {"app_name": " "}])
def test_invalid_configuration_is_rejected(overrides):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **overrides)


@pytest.mark.parametrize("level, exit_code", [("INFO", 0), ("INVALID", 1)])
def test_entry_point(level, exit_code):
    environment = {**os.environ, "APP_NAME": "Smoke Test", "APP_ENV": "testing", "LOG_LEVEL": level}
    result = subprocess.run(
        [sys.executable, "-m", "app.main"], cwd=ROOT, env=environment,
        capture_output=True, text=True, timeout=15, check=False,
    )
    assert result.returncode == exit_code, result.stderr
    if exit_code == 0:
        assert "Smoke Test starting" in result.stderr
        assert "Environment: testing" in result.stderr
        assert "Phase 1 environment check successful" in result.stderr
    else:
        assert "Invalid configuration for: log_level" in result.stderr
        assert "environment check successful" not in result.stderr
