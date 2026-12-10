"""Rebuild the TikTok download hub from tiktok.json.

For every post in tiktok.json this writes, next to the TikTok images in
w<week>/tiktok/<post-id>/:
  caption.txt                         the TikTok caption, ready to paste
  selfdone-w<week>-post<n>.zip        all pictures of the post in one file
and then rewrites README.md (the page Robin opens), newest week first.

Run from the repo root:  python3 tools/tiktok_hub.py
"""
import json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/selfdoneapp/selfdone-media/main"


def build():
    data = json.loads((ROOT / "tiktok.json").read_text(encoding="utf-8"))
    out = [
        "# SelfDone TikTok posts",
        "",
        "Everything for TikTok in one place. Newest week is at the top.",
        "",
        "**How to post (on your phone):**",
        "1. Tap **Download all pictures** for the post (or tap each picture, then press and hold it and choose *Save to Photos*).",
        "2. Tap the copy button in the corner of the caption box.",
        "3. TikTok → **+** → **Photo** → pick the pictures in order (01 first) → add a trending sound → paste the caption → post.",
        "",
    ]
    for wk in sorted(data["weeks"], key=lambda w: -w["week"]):
        w = wk["week"]
        out += [f"## Week {w}", ""]
        for p in sorted(wk["posts"], key=lambda p: p["n"]):
            folder = ROOT / f"w{w}" / "tiktok" / p["id"]
            imgs = sorted(folder.glob("[0-9][0-9].png"))
            if len(imgs) != p["slides"]:
                raise SystemExit(f"{folder}: expected {p['slides']} pictures, found {len(imgs)}")
            (folder / "caption.txt").write_text(p["caption"] + "\n", encoding="utf-8")
            zname = f"selfdone-w{w}-post{p['n']}.zip"
            with zipfile.ZipFile(folder / zname, "w", zipfile.ZIP_STORED) as z:
                for im in imgs:  # fixed date so a rebuild doesn't change the zip
                    info = zipfile.ZipInfo(f"w{w}-post{p['n']}-{im.name}", (2026, 1, 1, 0, 0, 0))
                    z.writestr(info, im.read_bytes())
            base = f"{RAW}/w{w}/tiktok/{p['id']}"
            thumbs = " ".join(
                f'<a href="{base}/{im.name}"><img src="w{w}/tiktok/{p["id"]}/{im.name}" width="96" alt="Picture {im.stem}"></a>'
                for im in imgs)
            out += [
                f"### Post {p['n']} · {p['when']} (Helsinki)",
                f"*{p['title']}* · {len(imgs)} pictures · [**Download all pictures**]({base}/{zname})",
                "",
                thumbs,
                "",
                "```text",
                p["caption"],
                "```",
                "",
            ]
    out += ["---", "",
            "Instagram pictures are in the same week folders (`w<week>/*.jpg`). "
            "This page is rebuilt by `tools/tiktok_hub.py` from `tiktok.json`.", ""]
    (ROOT / "README.md").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    build()
