default: sc-square.pdf
all: acda_main.pdf sc-square.pdf arxiv.pdf
%.pdf: %.tex table1.tex table2.tex references.bib
	latexmk -g -pdf -interaction=nonstopmode $*
arxiv.tex: sc-square.tex latex_cleanup.sh
	./latex_cleanup.sh sc-square.tex arxiv.tex
clear:
	latexmk -C
clean:
	latexmk -c
