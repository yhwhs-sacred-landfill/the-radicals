.DEFAULT_GOAL := open

PREFIX ?= $(HOME)/.global
prefix := $(DESTDIR)$(PREFIX)

LATEXMK ?= latexmk
PYTHON ?= python3
OPEN ?= xdg-open
TEXMFCACHE ?= $(CURDIR)/build/texmf-cache
TEXMFVAR ?= $(TEXMFCACHE)

PDF := build/the-radicals.pdf
INDEX := build/shapes.tex
TABLES := $(wildcard assembly/*.tsv)
TEX := ld/the-radicals.tex ld/layout.tex $(wildcard ld/chapters/*.tex)
FONTS := $(wildcard ld/fonts/*.otf ld/fonts/*.ttf)

.PHONY: open open-pdf pdf build
open open-pdf: pdf

pdf: build
	$(OPEN) "$(CURDIR)/$(PDF)"

build: $(PDF)

$(PDF): $(INDEX) $(TEX) $(FONTS)
	@mkdir -p "$(TEXMFCACHE)" "$(TEXMFVAR)"
	TEXMFCACHE="$(TEXMFCACHE)" TEXMFVAR="$(TEXMFVAR)" \
		$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error -outdir=build ld/the-radicals.tex

$(INDEX): ld/prepare_index.py $(TABLES)
	@mkdir -p "$(@D)"
	$(PYTHON) ld/prepare_index.py "$@"

book := $(PDF)
install_book_dir := $(prefix)/share/the-radicals
install_book := $(install_book_dir)/$(notdir $(book))
install_data := $(prefix)/lib/the-radicals
data := $(wildcard assembly/*.tsv)

.PHONY: install develop clean uninstall
install develop: build
	$(if $(filter develop,$@),install -d "$(install_book_dir)"; ln -sfnT "$(abspath $(book))",install -DT -m 644 "$(book)") "$(install_book)"
	@set -e; for file in $(data); do \
		$(if $(filter develop,$@),install -d "$(install_data)/$$(dirname "$$file")"; ln -sfnT "$(CURDIR)/$$file",install -DT -m 644 "$$file") "$(install_data)/$$file"; \
	done

clean:
	rm -rf -- build

uninstall:
	rm -f -- "$(install_book)"
	@set -e; for file in $(data); do rm -f -- "$(install_data)/$$file"; done
