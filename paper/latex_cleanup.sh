#!/bin/bash
# Removing all comments from a latex source and compile all included source files into one latex document.
# Taken from https://tex.stackexchange.com/questions/83663/utility-to-strip-comments-from-latex-source
#
# First argument source
# Second arumgent destination
# Example latex_cleanup.sh mytexfile.tex mytexfile_stripped.tex

if [ -z "$2" ]
then
    echo "Provide source and destination files"
    echo "Example: latex_cleanup.sh mytexfile.tex mytexfile_stripped.tex"
    exit
fi

latexpand --keep-includes --empty-comments "$1" > "$2"
sed -i '/^\s*%/d' "$2"
sed -i 's/\s\+%$//' "$2"
sed -i '/\\begin{comment}/,/\\end{comment}/d' "$2"
cat -s "$2" | sponge "$2"
#sed -i '1i \\\\pdfoutput=1' "$2"
