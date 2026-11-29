"""Install reviewed publication figure candidates into the visual journal index.

Pass the downloaded artifact directory from the curated-figure-review workflow.
The figure selection and short labels are editorial, not a Figure 1 heuristic.
"""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
SELECTIONS = json.loads((ROOT / "scripts/figure_selections.json").read_text())
LABELS = {
    "p002": "Mass and age constraints for α Cen",
    "p003": "Wavelength-dependent diameter",
    "p005": "Reconstructed circumbinary disks",
    "p006": "CHARIOT optical bench photograph",
    "p007": "SPICA-VIS detector fringes",
    "p009": "α Psc Ba–Bb orbit",
    "p011": "MWC 340 binary and disk images",
    "p012": "υ And b contrast limits",
    "p013": "FGK-star parameter diagram",
    "p014": "Symbiotic-star surface images",
    "p015": "δ Cep angular diameter and p factor",
    "p016": "β Aur visual orbit",
    "p017": "ζ And stellar surface maps",
    "p018": "Nova V1674 Her CHARA images",
    "p021": "Atlas visual orbit",
    "p022": "A-star companion frequencies",
    "p023": "HD 21278 age constraint",
    "p024": "HD 163296 inner disk images",
    "p025": "SPHERE and ALMA disk context images",
    "p026": "V742 Cas orbital solution",
    "p028": "W Ser reconstructed images",
    "p029": "ρ Cas H- and K-band images",
    "p031": "Polaris surface images",
    "p033": "WR 138 visual orbit",
    "p035": "AW Per orbital solution",
    "p037": "Companion spectral detections",
    "p039": "V838 Mon K-band reconstruction",
    "p040": "AC Her polar disk geometry",
    "p042": "τ Cet activity periodograms",
    "p044": "12 Com visual orbit",
    "p045": "MYSTIC dewar photograph",
    "p047": "HD 190073 inner disk images",
    "p049": "O-star companion mass ratios",
    "p050": "A-star companion frequencies",
    "p052": "ARMADA inner binary orbits",
    "p054": "κ Dra astrometric orbit",
    "p055": "MWC 166 A astrometric orbit",
    "p056": "Gl 486 b mass–radius context",
    "p057": "ε Cnc visual orbit",
    "p060": "ε Eri light-curve surface reconstructions",
    "p061": "ν Gem triple-star orbits",
    "p062": "WR 133 visual orbit",
    "p063": "α Del triple-star orbits",
    "p064": "WR 140 visual orbit",
    "p065": "Betelgeuse VLT/SPHERE images",
    "p066": "FU Ori disk temperature profile",
    "p069": "CL Lac reconstructed stellar images",
    "p070": "MIRC-X C-RED ONE camera",
    "p071": "HR 8799 e astrometric orbit",
    "p072": "η Car Brγ channel maps",
    "p073": "S2 orbit around Sgr A*",
    "p074": "GRAVITY camera calibration images",
    "p075": "Shack–Hartmann spot images",
    "p076": "θ¹ Ori B group imaging",
    "p077": "IRAS 17216−3801 NACO images",
    "p078": "S CrA Brγ line measurements",
    "p079": "BP Cru Brγ centroid shifts",
    "p080": "GRAVITY beam combiner photograph",
    "p081": "SS 433 Brγ interferometric signal",
}
# Further image-space crops remove neighboring tables/captions in a few PDF
# pages, retaining the result and the axes needed to interpret it.
CROPS = {
    "p016": (115, 200, 865, 645),
    "p025": (0, 95, 1000, 534),
    "p071": (55, 53, 970, 625),
}
ALT_SOURCES = {
    "p009": "https://arxiv.org/pdf/2603.09489",
    "p018": "https://arxiv.org/pdf/2512.05220",
}


def trim_whitespace(image):
    # Keep a small white margin around data and axes.
    difference = ImageChops.difference(image, Image.new("RGB", image.size, "white"))
    mask = difference.convert("L").point(lambda n: 255 if n > 12 else 0)
    bbox = mask.getbbox()
    if bbox:
        image = image.crop((max(0, bbox[0] - 10), max(0, bbox[1] - 10),
                            min(image.width, bbox[2] + 10), min(image.height, bbox[3] + 10)))
    return image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("candidates", type=Path)
    args = parser.parse_args()
    report = {row["id"]: row for row in json.loads((args.candidates / "report.json").read_text())}
    assert set(LABELS) == set(SELECTIONS)
    papers_path = ROOT / "data/publications.json"
    papers = json.loads(papers_path.read_text())
    by_id = {paper["id"]: paper for paper in papers}
    assert len(papers) == len(by_id) == 83
    target_dir = ROOT / "assets/publications"
    target_dir.mkdir(exist_ok=True)
    for paper_id, number in SELECTIONS.items():
        row = report[paper_id]
        assert row["selected"] == number and not row.get("error"), row
        image = Image.open(args.candidates / f"{paper_id}.webp").convert("RGB")
        if paper_id in CROPS:
            image = image.crop(CROPS[paper_id])
        image = trim_whitespace(image)
        image.save(target_dir / f"{paper_id}.webp", "WEBP", quality=84, method=6)
        paper = by_id[paper_id]
        paper["figure"] = f"Figure {number} · {LABELS[paper_id]}"
        paper["method"] = "Editorial selection from paper"
        paper["pdf_source"] = ALT_SOURCES.get(paper_id, row["source"])
    papers_path.write_text(json.dumps(papers, ensure_ascii=False, indent=2) + "\n")
    print(f"Installed {len(SELECTIONS)} reviewed figures; {len(papers)} publications total")


if __name__ == "__main__":
    main()
