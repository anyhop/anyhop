"""Exercise the privileged merge step without GitHub credentials or network."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml

WORKFLOW = (
    Path(__file__).resolve().parents[1] / ".github/workflows/dependabot-automerge.yml"
)


def _workflow():
    return yaml.safe_load(WORKFLOW.read_text())


def test_only_successful_check_completions_trigger_merge():
    workflow = _workflow()
    # PyYAML's YAML 1.1 loader interprets the Actions "on" key as True.
    trigger = workflow[True]["workflow_run"]
    assert trigger["types"] == ["completed"]
    assert set(trigger["workflows"]) == {"CI", "Supply Chain"}
    assert "conclusion == 'success'" in workflow["jobs"]["merge"]["if"]


@pytest.mark.parametrize(
    "files,token,expected_token",
    [
        ("uv.lock", "", "actions-token"),
        ("uv.lock", "workflow-token", "actions-token"),
        (".github/workflows/publish.yml", "workflow-token", "workflow-token"),
        ("docs/api.md\n.github/workflows/ci.yml", "workflow-token", "workflow-token"),
        (".github/workflows/publish.yml", "", None),
    ],
)
def test_merge_uses_workflow_permission_only_when_needed(
    tmp_path, files, token, expected_token
):
    gh = tmp_path / "gh"
    gh.write_text("""#!/usr/bin/env python3
import json, os, pathlib, sys
if sys.argv[1] == "api":
    print(os.environ["TEST_CHANGED_FILES"])
elif sys.argv[1:3] == ["pr", "merge"]:
    pathlib.Path(os.environ["TEST_MERGE_RECORD"]).write_text(json.dumps({
        "token": os.environ["GH_TOKEN"], "args": sys.argv[1:]
    }))
else:
    raise SystemExit(2)
""")
    gh.chmod(0o755)
    record = tmp_path / "merge.json"
    step = _workflow()["jobs"]["merge"]["steps"][-1]
    assert step["if"] == "steps.verify.outputs.merge == 'true'"
    result = subprocess.run(
        ["bash", "-c", step["run"]],
        env={
            **os.environ,
            "PATH": str(tmp_path) + os.pathsep + os.environ["PATH"],
            "GH_TOKEN": "actions-token",
            "WORKFLOW_MERGE_TOKEN": token,
            "GITHUB_REPOSITORY": "anyhop/anyhop",
            "PR_NUMBER": "56",
            "HEAD_SHA": "a" * 40,
            "TEST_CHANGED_FILES": files,
            "TEST_MERGE_RECORD": str(record),
        },
        capture_output=True,
        text=True,
        timeout=5,
    )
    if expected_token is None:
        assert result.returncode == 1
        assert "::error::" in result.stdout
        assert "DEPENDABOT_AUTOMERGE_TOKEN" in result.stdout
        assert not record.exists()
    else:
        assert result.returncode == 0, result.stderr
        merged = json.loads(record.read_text())
        assert merged["token"] == expected_token
        assert merged["args"] == [
            "pr",
            "merge",
            "56",
            "--repo",
            "anyhop/anyhop",
            "--rebase",
            "--match-head-commit",
            "a" * 40,
        ]
    assert "actions-token" not in result.stdout + result.stderr
    assert "workflow-token" not in result.stdout + result.stderr


@pytest.mark.parametrize(
    "ci,supply,allowed",
    [
        ("success", "success", True),
        ("failure", "success", False),
        ("success", "failure", False),
        ("missing", "success", False),
        ("success", "pending", False),
        ("success", "other-head", False),
        ("cancelled", "success", False),
    ],
)
def test_both_workflows_must_pass_on_the_same_head(tmp_path, ci, supply, allowed):
    gh = tmp_path / "gh"
    gh.write_text("""#!/usr/bin/env python3
import json, os, sys
path = sys.argv[2]
sha = os.environ["HEAD_SHA"]
bot = {"login": "dependabot[bot]"}
if "/actions/workflows/" in path:
    state = os.environ["SUPPLY" if "/supply-chain.yml/" in path else "CI_RESULT"]
    run = {
        "head_sha": "b" * 40 if state == "other-head" else sha,
        "status": "in_progress" if state == "pending" else "completed",
        "conclusion": "success" if state in ("other-head", "pending") else state,
    }
    print(json.dumps({"workflow_runs": [] if state == "missing" else [run]}))
elif "/commits?" in path:
    print(json.dumps([{"author": bot}]))
else:
    print(json.dumps({
        "state": "open", "draft": False, "user": bot, "base": {"ref": "main"},
        "head": {"repo": {"full_name": "anyhop/anyhop"},
                 "sha": sha, "ref": "dependabot/uv/example"},
    }))
""")
    gh.chmod(0o755)
    output = tmp_path / "output"
    output.touch()
    subprocess.run(
        ["bash", "-c", _workflow()["jobs"]["merge"]["steps"][0]["run"]],
        check=True,
        timeout=10,
        env={
            **os.environ,
            "PATH": str(tmp_path) + os.pathsep + os.environ["PATH"],
            "GITHUB_OUTPUT": str(output),
            "GITHUB_REPOSITORY": "anyhop/anyhop",
            "BASE_REF": "main",
            "HEAD_SHA": "a" * 40,
            "PULL_REQUESTS": '[{"number": 56}]',
            "CI_RESULT": ci,
            "SUPPLY": supply,
        },
    )
    assert ("merge=true" in output.read_text()) is allowed
