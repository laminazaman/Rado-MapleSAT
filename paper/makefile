default: acda_main.pdf
%.pdf: %.tex references.bib
	latexmk -g -pdf -interaction=nonstopmode $*
