"""drive_sync: finds the Drive folder, lays out an episode, never copies twice."""
import os
from pathlib import Path

import pytest

import drive_sync as ds


def _repo(tmp_path):
    r = tmp_path / "repo"
    (r / "overlays" / "ep001").mkdir(parents=True)
    (r / "overlays" / "ep001" / "01_pearls.png").write_bytes(b"png")
    (r / "overlays" / "ep001" / "thumbnail.jpg").write_bytes(b"jpg")
    (r / "posts").mkdir()
    (r / "posts" / "ep001-chahalo-post-copy.md").write_text("copy")
    (r / "posts" / "ep002-other-post-copy.md").write_text("other")
    return r


def test_env_var_wins(tmp_path):
    assert ds.find_drive_root({"BOBA_DRIVE_DIR": str(tmp_path)}) == tmp_path


def test_plan_episode_layout(tmp_path):
    r = _repo(tmp_path)
    video = tmp_path / "ep1.mp4"; video.write_bytes(b"mp4")
    plan = {str(d) for _, d in ds.plan_episode(1, final=video, root=r)}
    assert plan == {"overlays/01_pearls.png", "final/cover.jpg", "post-copy.md", "final/ep1.mp4"}


def test_missing_file_is_an_error(tmp_path):
    with pytest.raises(SystemExit):
        ds.plan_episode(1, final=tmp_path / "nope.mp4", root=_repo(tmp_path))


def test_episode_folder_reused_or_named(tmp_path):
    with pytest.raises(SystemExit):
        ds.episode_folder(tmp_path, 1)                          # new episode needs a name
    assert ds.episode_folder(tmp_path, 1, "ChaHalo Plano TX").name == "001 ChaHalo Plano TX"
    (tmp_path / "Episodes" / "001 ChaHalo Plano TX").mkdir(parents=True)
    assert ds.episode_folder(tmp_path, 1, "Different").name == "001 ChaHalo Plano TX"


def test_sync_twice_copies_once(tmp_path):
    r = _repo(tmp_path)
    dest = tmp_path / "drive" / "001 ChaHalo Plano TX"
    items = ds.plan_episode(1, root=r)
    assert len(ds.sync(items, dest)) == 3
    assert ds.sync(items, dest) == []
    assert (dest / "final" / "cover.jpg").read_bytes() == b"jpg"
    src = r / "posts" / "ep001-chahalo-post-copy.md"
    src.write_text("edited copy"); os.utime(src, (2e9, 2e9))
    assert ds.sync(items, dest) == [Path("post-copy.md")]


def test_plan_brand_uses_real_repo_files():
    dests = {str(d) for _, d in ds.plan_brand()}
    assert "Branding/logo.png" in dests and "Branding/avatar_1080.png" in dests
