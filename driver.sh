#!/bin/bash

# build first !!

ensure_directories() {

    if [ ! -d "solvers" ]; then
        mkdir solvers
    fi

    if [ ! -d "logs" ]; then
        mkdir logs
    fi

    if [ ! -d "logs/clauses" ]; then
        mkdir logs/clauses
    fi

    if [ ! -d "logs/clauses/cnf_files" ]; then
        mkdir logs/clauses/cnf_files
    fi

    if [ ! -d "logs/clauses/generation_time" ]; then
        mkdir logs/clauses/generation_time
    fi

    if [ ! -d "logs/rado-maplesat" ]; then
        mkdir logs/rado-maplesat
    fi

    if [ ! -d "logs/rado-maplesat/maplesat" ]; then
        mkdir logs/rado-maplesat/maplesat
    fi

    if [ ! -d "logs/rado-maplesat/lambda" ]; then
        mkdir logs/rado-maplesat/lambda
    fi

    if [ ! -d "logs/rado-maplesat/init" ]; then
        mkdir logs/rado-maplesat/init
    fi

    if [ ! -d "logs/rado-maplesat/phase-init" ]; then
        mkdir logs/rado-maplesat/phase-init
    fi

    if [ ! -d "logs/rado-maplesat/phase-reward" ]; then
        mkdir logs/rado-maplesat/phase-reward
    fi

    if [ ! -d "logs/rado-maplesat/neighbour" ]; then
        mkdir logs/rado-maplesat/neighbour
    fi

}

run_generate_clauses() {

    echo "Generating CNF files..."
    python3 code/generate_clauses.py $(( $1 - 1 )) "$2" "$3" "$4"
    python3 code/generate_clauses.py "$1" "$2" "$3" "$4"

}

solve_cnf() {

    sat_file="logs/clauses/cnf_files/clauses_$(( $1 - 1 ))_${2}.${3}.${4}.cnf"
    log_file="logs/clauses/cnf_files/clauses_${1}_${2}.${3}.${4}.cnf"

    if [[ ! -f "$sat_file" || ! -f "$log_file" ]]; then
        echo "CNF file does not exist."
        exit 1
    fi

    if [ "$mode" = "maplesat" ]; then
        flags="-rado-a=$a -rado-b=$b -rado-c=$c -rado-n=$result -rado-d=$d -rado-diag -rado-trace=1000"
    elif [ "$mode" = "lambda" ]; then
        flags="-rado-a=$a -rado-b=$b -rado-c=$c -rado-n=$result -rado-d=$d -rado-diag -rado-trace=1000 -rado-lambda=1.0"
    elif [ "$mode" = "init" ]; then
        flags="-rado-a=$a -rado-b=$b -rado-c=$c -rado-n=$result -rado-d=$d -rado-diag -rado-trace=1000 -rado-init=0.05"
    elif [ "$mode" = "phase-init" ]; then
        flags="-rado-a=$a -rado-b=$b -rado-c=$c -rado-n=$result -rado-d=$d -rado-diag -rado-trace=1000 -rado-phase-init"
    elif [ "$mode" = "phase-reward" ]; then
        flags="-rado-a=$a -rado-b=$b -rado-c=$c -rado-n=$result -rado-d=$d -rado-diag -rado-trace=1000 -rado-phase-reward=0.1"
    else
        flags="-rado-a=$a -rado-b=$b -rado-c=$c -rado-n=$result -rado-d=$d -rado-diag -rado-trace=1000 -rado-neighbour"
    fi

    echo "Running Rado-MapleSAT..."
    solvers/rado-maplesat/simp/maplesat_static $flags "$sat_file" > "logs/rado-maplesat/${mode}/sat_$(( $1 - 1 ))_${2}.${3}.${4}.txt"
    solvers/rado-maplesat/simp/maplesat_static $flags "$log_file" > "logs/rado-maplesat/${mode}/log_${1}_${2}.${3}.${4}.txt"

}

ensure_directories

result=$1
a=$2
b=$3
c=$4
mode=$5
d=$6

if [ $# -ne 6 ]; then
    echo "Usage: $0 <result> <a> <b> <c> <mode> <d>"
    echo "Modes: generate | maplesat | lambda | init | phase-init | phase-reward | neighbour"
    exit 1
fi

if [ "$mode" = "generate" ]; then
    run_generate_clauses "$result" "$a" "$b" "$c"
else
    solve_cnf "$result" "$a" "$b" "$c" "$mode" "$d"
fi

echo "Complete."