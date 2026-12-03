"""Regenerate the book's renamed Han font subsets from the printed index."""

import argparse
from datetime import date
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from fontTools import subset
from fontTools.ttLib import TTFont


def make_font(source, output, family, original_name, needed):
    with TTFont(source) as font:
        cmap = font.getBestCmap()
        characters = {character for character in needed if ord(character) in cmap}
        options = subset.Options()
        options.name_IDs = ["*"]
        options.name_legacy = True
        options.name_languages = ["*"]
        options.layout_features = []
        sub = subset.Subsetter(options=options)
        sub.populate(text="".join(sorted(characters)))
        sub.subset(font)

        postscript = family.replace(" ", "") + "-Regular"
        notice = f"Subset and renamed from {original_name} for The Radicals on {date.today()}."
        names = font["name"]
        values = {
            1: family,
            2: "Regular",
            3: postscript + " 1.0",
            4: family + " Regular",
            6: postscript,
            10: notice,
            16: family,
            17: "Regular",
            18: family + " Regular",
        }
        for record in list(names.names):
            if record.nameID in values:
                names.setName(values[record.nameID], record.nameID,
                              record.platformID, record.platEncID, record.langID)
        for name_id, value in values.items():
            names.setName(value, name_id, 3, 1, 0x0409)
        if "CFF " in font:
            cff = font["CFF "].cff
            cff.fontNames = [postscript]
            cff[0].FullName = family + " Regular"
            cff[0].FamilyName = family
        font.save(output)
    print(output.name, len(characters), output.stat().st_size)
    return characters


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("noto", type=Path, help="Noto Serif CJK TC Regular OpenType font")
    parser.add_argument("babelstone", type=Path, help="BabelStone Han TrueType font")
    parser.add_argument("--index", type=Path, default=Path("build/shapes.tex"))
    parser.add_argument("--output-dir", type=Path, default=Path("ld/fonts"))
    args = parser.parse_args()

    index = args.index.read_text(encoding="utf-8")
    needed = set("".join(re.findall(r"\\(?:indexentry|layout)\{([^}]+)\}", index)))
    if not needed:
        parser.error(f"no glyphs in {args.index}")
    sources = (
        (args.noto, "RadicalsHan.otf", "Radicals Han", "Noto Serif CJK TC"),
        (args.babelstone, "RadicalsHanSupplement.ttf", "Radicals Han Supplement", "BabelStone Han"),
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output_dir) as directory:
        staging = Path(directory)
        for source, output, family, original_name in sources:
            needed -= make_font(source, staging / output, family, original_name, needed)
        if needed:
            raise SystemExit(f"Missing glyphs: {''.join(sorted(needed))}")
        for _, output, _, _ in sources:
            (staging / output).replace(args.output_dir / output)


if __name__ == "__main__":
    main()
