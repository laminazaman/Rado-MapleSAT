#!/bin/bash

diagonal_polynomials() {

    a0=16
    lower="1"
    upper="a**3 + (a - 1)**2"
    max=1

    S0_file="S0.txt"
    G0_file="G0.txt"
    S_file="S.txt"
    C_file="C.txt"

    echo "Finding polynomials..."
    python polynomials.py "$a0" "$lower" "$upper" "$max" "$S0_file" "$G0_file" "$S_file" "$C_file"

}

diagonal_solve() {

    k=3
    a="a"
    b="-a"
    c="a-1"

    S_file="diagPolynomials.txt"
    log_file="log.txt"

    echo "Solving..."
    python solve.py "$k" "$a" "$b" "$c" "$S_file" "$log_file"

}

a=$1
b=$2
c=$3
mode=$4

if [ $# -ne 4 ]; then
    echo "Usage: $0 <a> <b> <c> <mode>"
    echo "Mode: polynomials, solve, both"
    exit 1
fi

if [ "$a" = "a" ] && [ "$b" = "-a" ] && [ "$c" = "a-1" ]; then

    cd diagonal

    if [ "$mode" = "polynomials" ]; then
        diagonal_polynomials
    elif [ "$mode" = "solve" ]; then
        diagonal_solve
    elif [ "$mode" = "both" ]; then
        diagonal_polynomials
        diagonal_solve
    fi

fi

echo "Complete."