"""Copy an episode's files into the Boba Index Google Drive folder.

Works through Google Drive for Desktop: Drive shows up as a normal folder on the Mac,
so this is a plain file copy (no API keys, no OAuth). Drive uploads it in the background.

    python drive_sync.py 1 --final ~/Movies/CapCut/ep001_final.mp4 --captions ~/Movies/ep001.srt
    python drive_sync.py --brand          # refresh Drive > Boba Index > Branding

Drive layout (mirrors the Fly the Ranks folder):

    Boba Index/
      Branding/                 logo, banner, watermark, social avatar, channel-identity.md
      Launch kit/               docs/launch-kit.md
      Episodes/
        001 ChaHalo Plano TX/
          final/                final video, captions (.srt), cover (thumbnail.jpg)
          overlays/             everything in overlays/ep001/ (scorecard PNGs, motion overlay)
          post-copy.md          posts/ep001-*.md
          raw/                  (yours: drop camera footage here by hand)

Running it twice is safe: a file is only copied when it is new or changed (size + modified time).
"""
import argparse
import glob
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DRIVE_FOLDER = "Boba Index"


def find_drive_root(env=os.environ):
    """The local 'Boba Index' folder inside Google Drive for Desktop.

    BOBA_DRIVE_DIR wins if set. Otherwise look for ~/Library/CloudStorage/GoogleDrive-*/My Drive/Boba Index.
    """
    if env.get("BOBA_DRIVE_DIR"):
        return Path(env["BOBA_DRIVE_DIR"]).expanduser()
    hits = sorted(glob.glob(str(Path.home() / "Library/CloudStorage/GoogleDrive-*/My Drive" / DRIVE_FOLDER)))
    if len(hits) == 1:
        return Path(hits[0])
    if not hits:
        raise SystemExit("Can't find 'My Drive/Boba Index'. Install Google Drive for Desktop and sign in to the "
                         "account that owns the folder, or set BOBA_DRIVE_DIR to its path.")
    raise SystemExit("More than one Google account has a 'Boba Index' folder:\n  " + "\n  ".join(hits)
                     + "\nSet BOBA_DRIVE_DIR to the one to use.")


def episode_folder(drive_root, episode_no, name=None):
    """'Episodes/001 <name>'. Reuses an existing folder that starts with '001 ' so you never get two."""
    eps = Path(drive_root) / "Episodes"
    prefix = f"{episode_no:03d}"
    existing = sorted(p for p in eps.glob(prefix + "*") if p.is_dir()) if eps.exists() else []
    if existing:
        return existing[0]
    if not name:
        raise SystemExit(f"No Episodes/{prefix} folder yet: pass --name, e.g. --name 'ChaHalo Plano TX'.")
    return eps / f"{prefix} {name}"


def copy_if_changed(src, dst):
    """Copy src to dst unless dst already has the same size and is at least as new. Returns True if copied."""
    src, dst = Path(src), Path(dst)
    if dst.exists():
        s, d = src.stat(), dst.stat()
        if s.st_size == d.st_size and int(s.st_mtime) <= int(d.st_mtime):
            return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def plan_episode(episode_no, final=None, captions=None, root=ROOT):
    """List of (source file, path inside the episode folder). Pure: touches nothing."""
    root = Path(root)
    items = []
    ov = root / "overlays" / f"ep{episode_no:03d}"
    if ov.exists():
        for f in sorted(p for p in ov.rglob("*") if p.is_file()):
            rel = f.relative_to(ov)
            items.append((f, Path("final") / "cover.jpg" if rel.name == "thumbnail.jpg" else Path("overlays") / rel))
    for f in sorted((root / "posts").glob(f"ep{episode_no:03d}-*.md")):
        items.append((f, Path("post-copy.md")))
    if final:
        items.append((Path(final).expanduser(), Path("final") / Path(final).name))
    if captions:
        items.append((Path(captions).expanduser(), Path("final") / Path(captions).name))
    for src, _ in items:
        if not src.exists():
            raise SystemExit(f"Not found: {src}")
    return items


def plan_brand(root=ROOT):
    """Paths are relative to the 'Boba Index' folder itself."""
    root = Path(root)
    names = ["logo.png", "banner.png", "watermark.png", "channel-identity.md", "social/avatar_1080.png",
             "social/profile_preview.png"]
    items = [(root / "brand" / n, Path("Branding") / Path(n).name) for n in names]
    items.append((root / "docs" / "launch-kit.md", Path("Launch kit") / "launch-kit.md"))
    return [(s, d) for s, d in items if s.exists()]


def sync(items, dest):
    copied = [rel for src, rel in items if copy_if_changed(src, Path(dest) / rel)]
    for rel in copied:
        print("  copied", rel)
    print(f"{len(copied)} copied, {len(items) - len(copied)} already up to date -> {dest}")
    return copied


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("episode", type=int, nargs="?", help="episode number, e.g. 1")
    ap.add_argument("--name", help="folder name for a new episode, e.g. 'ChaHalo Plano TX'")
    ap.add_argument("--final", help="the finished vertical video you exported")
    ap.add_argument("--captions", help="captions file (.srt)")
    ap.add_argument("--brand", action="store_true", help="also refresh Branding/ and Launch kit/")
    a = ap.parse_args(argv)
    if a.episode is None and not a.brand:
        ap.error("give an episode number, --brand, or both")
    drive = find_drive_root()
    if a.brand:
        sync(plan_brand(), drive)
    if a.episode is not None:
        sync(plan_episode(a.episode, a.final, a.captions), episode_folder(drive, a.episode, a.name))


if __name__ == "__main__":
    main()
