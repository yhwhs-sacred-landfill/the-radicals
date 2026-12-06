# The Radicals

A course in 1,000 Jōyō Kanji and Traditional Hanzi. Each entry pairs a
keyword with a short cue for recalling the written form. The lessons place
reusable parts before their compounds and group related forms such as
國 and 国.

Run `make` or `make pdf` to build and open the book. Use `make build` to
prepare it for installation. LuaLaTeX, latexmk, and Python 3.9+ build
[the PDF](build/the-radicals.pdf) using the bundled Han fonts.

`make install` copies the PDF and study data into the selected `PREFIX`,
which defaults to `~/.global`. `make develop` links the same outputs to
the checkout. `make clean` removes local build outputs, and
`make uninstall` removes this book's installed files.

The study table gives one keyword and a short memory cue for each character
in lesson order. The lookup uses the same keywords and links to the parts.
[Study table](assembly/study.tsv)

The selection starts with N5–N3 kanji from the local RTK table and
Traditional forms from levels 1–3 of the author’s 2012 HSK study export.
Counting shared forms once gives 945. The other 55 include common forms
from later levels, related forms, and characters used in the manuscripts.
[RTK table](https://github.com/sdcr/heisig-kanjis)

The shape table gives the visible parts of each
character in Unicode ideographic description notation. A dash marks a
shape to learn whole. An equals sign points to a related written form.
Placement and relative stroke length follow the printed glyph. The build
records the Unicode layout notation in TeX comments.
[Shape table](assembly/shapes.tsv)

The kana table gives the source characters and readings for the base kana.
[Kana table](assembly/kana.tsv)

[The source inventory](assembly/coverage.tsv) gives one occurrence per
sign in the working trees and reachable Git history of A, Sudocode,
We The Nameless, YHWH, ywnix, learn-different, jwnix, and lord, and in
the linked Burn Math Class and Old Books sources. It includes filenames,
decoded Unicode escapes, embedded PDF text, and text from word
processor and ebook files. Paths are relative to the named source tree.
Historical entries use Git blob IDs and can be read with
`git cat-file -p <blob>` from that repository.

The inventory treats manuscript excerpts, author notes, and characters used
in app fixtures as usage. Its scope excludes bulk imported dictionaries and
editions, third-party packages, duplicate builds, and range endpoints used
only in regular expressions. Characters visible only in raster images may
fall outside the inventory.

The approach draws on James W. Heisig’s *Remembering the Kanji 1* and
Heisig and Timothy W. Richardson’s *Remembering Traditional Hanzi*,
using the author’s notes on both.
[The Joy of Heisiging](../../tower-of-ivory/learn-different/compilation/zanmen/WE-side-quests/the-joy-of-heisiging)
· [The Heisig Radicals](../../we-the-nameless/compilation/we/10-dudetheyreontome/radicalization/The%20Heisig%20Radicals.md)
