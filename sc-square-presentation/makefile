PDF=main.pdf
TEX=main.tex

all: $(PDF)

$(PDF): $(TEX) slides/*.tex refs.bib
	pdflatex -shell-escape main.tex
	bibtex main || true
	pdflatex -shell-escape main.tex
	pdflatex -shell-escape main.tex

clean:
	rm -f *.aux *.log *.nav *.out *.snm *.toc *.bbl *.blg *.pdf

.PHONY: all clean
