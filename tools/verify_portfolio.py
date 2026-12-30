"""Check the committed portfolio without downloading project repositories."""

import re
import xml.etree.ElementTree as ET

from build_portfolio import CARDS, FRAME_COUNT, ROOT, load_projects
from PIL import Image


def verify():
    projects = load_projects()
    repos = [project["repository"] for project in projects]
    assert len(repos) == len(set(repos)), "Duplicate repository in the manifest"
    for project in projects:
        repository = project["repository"]
        assert re.fullmatch(r"[a-zA-Z0-9_-]+", repository)
        assert re.fullmatch(r"[0-9a-f]{40}", project["revision"])
        for field in (
            "title",
            "category",
            "subtitle",
            "description",
            "still",
            "motion",
        ):
            assert project[field], f"Missing {repository}.{field}"
        with Image.open(CARDS / "projects" / f"{repository}.webp") as thumbnail:
            assert thumbnail.format == "WEBP"
            assert thumbnail.width > 200 and thumbnail.height > 100
            thumbnail.verify()
    with Image.open(CARDS / "portfolio.gif") as animation:
        assert animation.n_frames == FRAME_COUNT
        animation.seek(FRAME_COUNT - 1)
        animation.load()
    with Image.open(CARDS / "portfolio.png") as still:
        still.verify()
    for asset in [ROOT / "research.svg", *CARDS.glob("*.svg")]:
        ET.parse(asset)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    paths = re.findall(r'src="([^"\n]+)"', readme)
    paths.extend(re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme))
    for path in paths:
        if "://" not in path:
            assert (ROOT / path).is_file(), f"Missing README image {path}"
    gallery = (ROOT / "docs/source/gallery.rst").read_text(encoding="utf-8")
    for project in projects:
        repository = project["repository"]
        docs_path = project.get("docs_path", "")
        assert f"cards/projects/{repository}.webp" in gallery
        assert (
            f"https://akarisdimitry.github.io/{repository}/{docs_path}gallery.html"
            in readme
        )
    print(
        f"Verified {len(repos)} project entries, {FRAME_COUNT} frames and README assets."
    )


if __name__ == "__main__":
    verify()
