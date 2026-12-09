"""验证 Seedance 素材引用示例复用现有 Videos SDK。"""
from __future__ import annotations

import runpy
from pathlib import Path

import pytest


def test_seedance_asset_reference_example_uses_generic_video_string_fields(
    capsys: pytest.CaptureFixture[str],
) -> None:
    example = runpy.run_path(
        str(Path(__file__).parents[1] / "examples/seedance_asset_reference.py"),
    )
    request = example["build_request"]()

    assert request["model"] == "doubao-seedance-1-0-pro-fast-251015"
    assert request["frame_images"][0]["image_url"]["url"].startswith("asset://gr/")
    assert request["input_references"][0]["image_url"]["url"].startswith("asset:asset-gr-")
    assert request["input_references"][1]["video_url"]["url"].startswith("https://")
    assert request["input_references"][2]["audio_url"]["url"].startswith("asset:asset-gr-")

    example["main"]()
    output = capsys.readouterr().out
    assert '"id": "job_gr_asset"' in output
    assert "sk-local-example" not in output
