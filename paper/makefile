default: acda_main.pdf
%.pdf: %.tex references.bib
	latexmk -g -pdf -interaction=nonstopmode $*
clear:
	latexmk -C
clean:
	latexmk -c
