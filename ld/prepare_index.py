"""Typeset the study course and component lookup tables."""

import sys
import unicodedata
from pathlib import Path


ASSEMBLY = Path("assembly")
STUDY_COUNT = 1000
LESSON_SIZE = 100
LAYOUTS = dict.fromkeys("⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻", 2) | dict.fromkeys("⿲⿳", 3)
MARKS = {
    "々": "repeat the preceding character",
    "〇": "zero",
    "ー": "lengthen the preceding vowel",
    "ゝ": "repeat the preceding hiragana",
}
TEX_ESCAPE = str.maketrans({
    "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}", "\\": r"\textbackslash{}",
})


def rows(filename, field_count):
    path = ASSEMBLY / filename
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        fields = line.split("\t")
        if len(fields) != field_count or not all(fields):
            raise ValueError(f"{path}:{line_number} needs {field_count} tab-separated fields")
        yield fields


def kana_variant(glyph, shapes):
    name = unicodedata.name(glyph)
    if name.startswith("HALFWIDTH KATAKANA"):
        return "=" + unicodedata.normalize("NFKC", glyph), "halfwidth"
    if name.startswith(("HIRAGANA LETTER SMALL ", "KATAKANA LETTER SMALL ")):
        parent = unicodedata.lookup(name.replace(" SMALL ", " "))
        return "=" + parent, "small " + shapes[parent][1]
    base, *marks = unicodedata.normalize("NFD", glyph)
    if marks and base in shapes:
        mark = "dakuten" if marks == ["\u3099"] else "handakuten"
        sound = name.split()[-1].lower()
        reading = {"zi": "ji", "di": "ji", "du": "zu"}.get(sound, sound)
        return "=" + base, f"{reading} with {mark}"
    raise ValueError(f"missing kana entry for {glyph} ({name})")


def load_entries(used):
    shapes = {}
    sounds = {}
    for glyph, recipe, keyword in rows("shapes.tsv", 3):
        if len(glyph) != 1 or glyph in shapes:
            raise ValueError(f"invalid or duplicate shape {glyph!r}")
        shapes[glyph] = recipe, keyword
    for sound, hira, hira_parent, kata, kata_parent in rows("kana.tsv", 5):
        sounds[hira] = "~" + hira_parent, sound
        sounds[kata] = "~" + kata_parent, sound
    for glyph, label in MARKS.items():
        sounds[glyph] = "-", label
    for glyph in sorted(used.keys() - shapes.keys() - sounds.keys()):
        normalized = unicodedata.normalize("NFKC", glyph)
        name = unicodedata.name(glyph)
        if name.startswith("CJK COMPATIBILITY IDEOGRAPH"):
            shapes[glyph] = "=" + normalized, "compatibility form"
        elif name.startswith("KANGXI RADICAL"):
            shapes[glyph] = "=" + normalized, name.removeprefix("KANGXI RADICAL ").lower()
        elif name.startswith("BOPOMOFO LETTER"):
            sounds[glyph] = "-", name.removeprefix("BOPOMOFO LETTER ").lower()
        elif "HIRAGANA" in name or "KATAKANA" in name:
            sounds[glyph] = kana_variant(glyph, sounds)
        else:
            raise ValueError(f"missing component recipe for {glyph} (U+{ord(glyph):04X})")
    return shapes, sounds


def components(recipe):
    if recipe == "-":
        return ()
    if recipe[0] in "=~" and len(recipe) == 2:
        return (recipe[1],)
    if recipe[0] not in LAYOUTS:
        raise ValueError("expected an ideographic description character")
    slots = 1
    parts = []
    for token in recipe:
        if slots == 0:
            raise ValueError("extra component after the recipe is complete")
        slots -= 1
        if token in LAYOUTS:
            slots += LAYOUTS[token]
        else:
            parts.append(token)
    if slots:
        raise ValueError("recipe ends before all positions are filled")
    return parts


def validate(entries):
    done = set()
    active = set()

    def visit(glyph):
        if glyph in active:
            raise ValueError(f"cycle through {glyph}")
        if glyph in done:
            return
        active.add(glyph)
        recipe, _ = entries[glyph]
        try:
            for part in components(recipe):
                if part not in entries:
                    raise ValueError(f"unknown component {part}")
                visit(part)
        except ValueError as error:
            raise ValueError(f"{glyph} {recipe}: {error}") from None
        active.remove(glyph)
        done.add(glyph)

    for glyph in entries:
        visit(glyph)


def render_parts(recipe):
    if recipe[0] == "=":
        return r"\formof{" + recipe[1] + "}"
    if recipe[0] == "~":
        return r"\fromform{" + recipe[1] + "}"
    return r"\,".join(rf"\piece{{{part}}}" for part in components(recipe))


def render_index(used, shapes, sounds, study):
    entries = shapes | sounds
    lines = [r"\def\CharacterCount{" + str(len(used)) + "}"]
    for glyph, (recipe, keyword) in sorted(entries.items()):
        if glyph in study:
            keyword, _ = study[glyph]
        if recipe[0] in LAYOUTS:
            lines.append(f"% {glyph} {recipe}")
        lines.append(
            rf"\declareentry{{{ord(glyph)}}}{{{render_parts(recipe)}}}"
            rf"{{{keyword.translate(TEX_ESCAPE)}}}"
        )
    for macro, index in (("HanIndex", shapes), ("SoundIndex", sounds)):
        lines.append(f"\\newcommand{{\\{macro}}}{{%")
        for glyph in sorted(index):
            marker = r"\attested" if glyph in used else ""
            lines.append(rf"\indexentry{{{glyph}}}{{{marker}}}%")
        lines.append("}")
    return "\n".join(lines) + "\n"


def load_study(shapes):
    study = {}
    for glyph, keyword, mnemonic in rows("study.tsv", 3):
        if glyph not in shapes:
            raise ValueError(f"study character {glyph!r} has no shape entry")
        if glyph in study:
            raise ValueError(f"duplicate study character {glyph}")
        study[glyph] = keyword, mnemonic
    if len(study) != STUDY_COUNT:
        raise ValueError(f"expected {STUDY_COUNT} study characters, got {len(study)}")
    return study


def render_study(study):
    lines = [r"\newcommand{\StudyCourse}{%"]
    for number, (glyph, (keyword, mnemonic)) in enumerate(study.items(), 1):
        if (number - 1) % LESSON_SIZE == 0:
            last = min(number + LESSON_SIZE - 1, len(study))
            lines.append(rf"\bookchapter{{{number}--{last}}}%")
        lines.append(
            rf"\studyentry{{{number}}}{{{glyph}}}"
            rf"{{{keyword.translate(TEX_ESCAPE)}}}{{{mnemonic.translate(TEX_ESCAPE)}}}%"
        )
    lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    used = {}
    for glyph, project, source in rows("coverage.tsv", 3):
        if len(glyph) != 1 or glyph in used:
            raise ValueError(f"invalid or duplicate source glyph {glyph!r}")
        used[glyph] = project, source
    shapes, sounds = load_entries(used)
    validate(shapes | sounds)
    study = load_study(shapes)
    output = Path(sys.argv[1])
    pending = output.with_suffix(".tmp")
    pending.write_text(render_index(used, shapes, sounds, study) + render_study(study), encoding="utf-8")
    pending.replace(output)


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        sys.exit(str(error))
