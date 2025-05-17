default: sc-square.pdf
all: acda_main.pdf sc-square.pdf arxiv.pdf
%.pdf: %.tex references.bib
	latexmk -g -pdf -interaction=nonstopmode $*
clear:
	latexmk -C
clean:
	latexmk -c
