"""Build the portfolio assets from reproducible examples in sibling repositories."""

import argparse
import json
from contextlib import ExitStack
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "portfolio/projects.json"
CARDS = ROOT / "cards"
COLORS = ("#e0eaf9", "#e8dff8", "#d9efe5", "#fbe4da")
INK = "#263c53"
MUTED = "#586f87"
BACKGROUND = "#f7f8fc"
CARD_WIDTH = 342
CARD_HEIGHT = 250
GAP = 13
MARGIN = 24
HEADER = 84
FRAME_COUNT = 24


def load_projects():
    """Return the ordered collection and its source revisions."""
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def font(size):
    return ImageFont.load_default(size=size)


def fitted(image, size):
    """Fit the complete original visualization without cutting off axes."""
    return ImageOps.contain(image.convert("RGB"), size, Image.Resampling.LANCZOS)


def make_thumbnail(image, destination):
    image = fitted(image, (720, 480))
    image.save(destination, "WEBP", quality=92, method=6)


def mosaic(projects, images, animated=False):
    columns = 4
    rows = (len(projects) + columns - 1) // columns
    width = 2 * MARGIN + columns * CARD_WIDTH + (columns - 1) * GAP
    height = HEADER + 2 * MARGIN + rows * CARD_HEIGHT + (rows - 1) * GAP
    canvas = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    draw.text((MARGIN, 20), "Scientific computing in motion", fill=INK, font=font(35))
    draw.text(
        (MARGIN, 60),
        f"{len(projects)} reproducible project demonstrations"
        "  ·  Physics / chemistry / mathematics / graphics / simulations",
        fill=MUTED,
        font=font(18),
    )
    for index, (project, image) in enumerate(zip(projects, images, strict=True)):
        row, column = divmod(index, columns)
        row_count = min(columns, len(projects) - row * columns)
        offset = (columns - row_count) * (CARD_WIDTH + GAP) // 2
        x = MARGIN + offset + column * (CARD_WIDTH + GAP)
        y = MARGIN + HEADER + row * (CARD_HEIGHT + GAP)
        accent = COLORS[(row + column) % len(COLORS)]
        draw.rounded_rectangle(
            (x, y, x + CARD_WIDTH, y + CARD_HEIGHT),
            radius=13,
            fill="white",
            outline="#dce4ee",
            width=2,
        )
        draw.rounded_rectangle(
            (x + 7, y + 7, x + CARD_WIDTH - 7, y + 48), 8, fill=accent
        )
        draw.text((x + 16, y + 17), project["title"], fill=INK, font=font(22))
        if animated:
            draw.ellipse(
                (x + CARD_WIDTH - 26, y + 24, x + CARD_WIDTH - 18, y + 32),
                fill="#4a9a83",
            )
        preview = fitted(image, (CARD_WIDTH - 20, 151))
        canvas.paste(
            preview,
            (
                x + (CARD_WIDTH - preview.width) // 2,
                y + 54 + (151 - preview.height) // 2,
            ),
        )
        draw.text((x + 12, y + 211), project["category"], fill=INK, font=font(14))
        draw.text((x + 12, y + 229), project["subtitle"], fill=MUTED, font=font(13))
    return canvas


def write_gallery(projects):
    lines = [
        "Project gallery",
        "===============",
        "",
        "Each preview comes from code and data in the linked repository. The source",
        "revisions used to build this collection are recorded in the portfolio manifest.",
        "",
        ".. image:: ../../cards/portfolio.gif",
        "   :alt: Animated overview of the project examples",
        "   :width: 100%",
        "",
        "Select a project to explore its full-size figures, animations, examples and API.",
        "",
    ]
    for project in projects:
        repository = project["repository"]
        title = project["title"]
        github = f"https://github.com/AkarisDimitry/{repository}"
        website = f"https://akarisdimitry.github.io/{repository}/"
        documentation = website + project.get("docs_path", "")
        gallery = documentation + "gallery.html"
        lines.extend(
            [
                title,
                "-" * len(title),
                "",
                project["description"],
                "",
                f".. image:: ../../cards/projects/{repository}.webp",
                f"   :alt: {project['subtitle']}",
                f"   :target: {gallery}",
                "   :width: 680px",
                "",
                f"`Source code and README <{github}>`__ · `Documentation <{documentation}>`__ · "
                f"`Full gallery and animation <{gallery}>`__",
                "",
            ]
        )
        if repository == "Chemometrics":
            lines.extend(
                [
                    "The original `FAPV project <https://github.com/AkarisDimitry/FAPV_FourWay_Chromatographic_Alignment>`__",
                    "is integrated into Chemometrics and provides a compatibility API.",
                    "",
                ]
            )
    lines.extend(
        [
            "Related scientific computing",
            "----------------------------",
            "",
            "`Molecular-Dynamic-Cuda <https://github.com/AkarisDimitry/Molecular-Dynamic-Cuda>`__",
            "provides a related CPU/OpenCL molecular dynamics implementation and",
            "`documentation <https://akarisdimitry.github.io/Molecular-Dynamic-Cuda/>`__.",
            "",
            "Reproducible developer tools",
            "----------------------------",
            "",
            "* `Random Repo <https://github.com/AkarisDimitry/random-repo>`__ creates",
            "  deterministic local Git fixtures with measured generation performance.",
            "  Explore the `animated history gallery <https://akarisdimitry.github.io/random-repo/gallery.html>`__.",
            "* `Unified Dummy Git History <https://github.com/AkarisDimitry/dummy-random-repo>`__",
            "  preserves the two original synthetic histories, provides verified file snapshots,",
            "  and includes an inspection API and `archive gallery <https://akarisdimitry.github.io/dummy-random-repo/gallery.html>`__.",
            "",
        ]
    )
    (ROOT / "docs/source/gallery.rst").write_text("\n".join(lines), encoding="utf-8")


def build(workspace):
    """Regenerate the static and animated overview from the source projects."""
    projects = load_projects()
    thumbnails = CARDS / "projects"
    thumbnails.mkdir(parents=True, exist_ok=True)
    stills = []
    with ExitStack() as stack:
        animations = []
        for project in projects:
            source = workspace / project["repository"]
            with Image.open(source / project["still"]) as still:
                make_thumbnail(still, thumbnails / f"{project['repository']}.webp")
                stills.append(still.convert("RGB"))
            animations.append(
                stack.enter_context(Image.open(source / project["motion"]))
            )
        mosaic(projects, stills).save(CARDS / "portfolio.png", optimize=True)
        frames = []
        for number in range(FRAME_COUNT):
            previews = []
            for animation in animations:
                animation.seek(
                    round(number * (animation.n_frames - 1) / (FRAME_COUNT - 1))
                )
                previews.append(animation.convert("RGB"))
            frame = mosaic(projects, previews, animated=True)
            frames.append(frame.quantize(colors=160, method=Image.Quantize.FASTOCTREE))
        frames[0].save(
            CARDS / "portfolio.gif",
            save_all=True,
            append_images=frames[1:],
            duration=150,
            loop=0,
            optimize=True,
            disposal=2,
        )
    write_gallery(projects)
    print(
        f"Built {len(projects)} project thumbnails and {FRAME_COUNT} animation frames."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=ROOT.parent)
    build(parser.parse_args().workspace.resolve())


if __name__ == "__main__":
    main()
