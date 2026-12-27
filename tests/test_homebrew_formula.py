"""The Homebrew formula's headless product boundary and its release updater.

Two things are guarded here:

* the formula and every other native channel consume the same genuinely
  headless base wheel — no channel-specific surgery can drift; and
* `scripts/update-homebrew-formula.py` fills the formula's own `url`/`sha256`
  from PyPI and its resource blocks from uv.lock, and is idempotent.

The formula itself is exercised by `brew test` on clean runners in the tap; this
suite is the in-repo artifact assertion that keeps the two from drifting.
"""

from __future__ import annotations

import importlib.util
import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FORMULA = ROOT / "packaging" / "homebrew" / "anyhop.rb"
UPDATER = ROOT / "scripts" / "update-homebrew-formula.py"


@pytest.fixture(scope="module")
def formula_text() -> str:
    return FORMULA.read_text()


def _load_updater():
    spec = importlib.util.spec_from_file_location("update_homebrew_formula", UPDATER)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- formula structure ------------------------------------------------------


def test_formula_pins_the_current_bottled_python(formula_text):
    assert 'depends_on "python@3.14"' in formula_text
    assert 'depends_on "python@3.13"' not in formula_text


def test_formula_has_native_service_and_caveats(formula_text):
    # Portable brew supervision (launchd on macOS, systemd --user on Linux) of
    # the stable `anyhop applier` shim, plus a caveat steering to brew services.
    assert re.search(r"service do\b", formula_text)
    assert 'run [opt_bin/"anyhop", "applier"]' in formula_text
    assert re.search(r'ANYHOP_SERVICE:\s+"1"', formula_text)
    assert re.search(r'ANYHOP_SERVICE_OWNER:\s+"homebrew"', formula_text)
    assert re.search(r"ANYHOP_SERVICE_PREFIX:\s+opt_prefix\.to_s", formula_text)
    assert re.search(r"PATH:\s+std_service_path_env", formula_text)
    assert "keep_alive true" in formula_text
    assert "def caveats" in formula_text
    assert "brew services start anyhop" in formula_text
    # The caveat must actively steer away from the competing user unit.
    assert "anyhop daemon install" in formula_text


def test_formula_relies_on_the_shared_headless_wheel(formula_text):
    # No channel-specific deletion: the wheel itself is the product boundary.
    install = formula_text.split("def install", 1)[1].split("service do", 1)[0]
    assert "virtualenv_install_with_resources" in install
    assert "rm " not in install
    # The formula test still proves the bundled Web UI landed in the keg.
    test_block = formula_text.split("test do", 1)[1]
    assert 'assert_path_exists "#{site}/assets/index.html"' in test_block


def test_release_pins_resources_from_the_lockfile(formula_text):
    """The tap formula gets every runtime dependency's sdist from uv.lock, even
    when the pins committed here lag it (Dependabot only edits uv.lock)."""
    mod = _load_updater()
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    stale = re.sub(r'sha256 "[0-9a-f]{64}"', f'sha256 "{"0" * 64}"', formula_text)
    out = mod.rewrite_resources(stale, lock)
    sdists = {p["name"]: p["sdist"] for p in lock["package"] if "sdist" in p}
    pins = re.findall(
        r'resource "([^"]+)" do\n\s*url "([^"]+)"\n\s*sha256 "([0-9a-f]{64})"', out
    )
    assert {name for name, _, _ in pins} == {"packaging", "pyyaml", "pycountry"}
    for name, url, sha in pins:
        assert url == sdists[name]["url"]
        assert f"sha256:{sha}" == sdists[name]["hash"]
    # The package's own source is not a resource and stays as it was.
    assert out.count("0" * 64) == 1


def test_release_rejects_a_missing_resource(formula_text):
    mod = _load_updater()
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    with pytest.raises(mod.UpdateError, match="runtime"):
        mod.rewrite_resources(formula_text.replace('"pyyaml"', '"other"'), lock)


# ---- the release updater ----------------------------------------------------


def test_updater_rewrites_only_the_source_url_and_sha(formula_text):
    mod = _load_updater()
    url = "https://files.pythonhosted.org/packages/ab/cd/anyhop-0.1.9.tar.gz"
    sha = "a" * 64
    out = mod.rewrite_source(formula_text, url, sha)

    # The package's own url/sha are updated...
    assert f'url "{url}"' in out
    assert f'sha256 "{sha}"' in out
    # ...and the resource pins are untouched.
    resources = formula_text[formula_text.index("\n  resource ") :]
    assert out.endswith(resources)
    # Exactly one url/sha256 changed: the resources still hold their own values.
    assert out.count(f'sha256 "{sha}"') == 1


def test_updater_is_idempotent(formula_text):
    mod = _load_updater()
    url = "https://example.invalid/anyhop-0.1.9.tar.gz"
    sha = "b" * 64
    once = mod.rewrite_source(formula_text, url, sha)
    twice = mod.rewrite_source(once, url, sha)
    assert once == twice


def test_updater_rejects_a_mangled_formula():
    mod = _load_updater()
    with pytest.raises(mod.UpdateError, match="url/sha256"):
        mod.rewrite_source("class Anyhop < Formula\nend\n", "u", "s")
