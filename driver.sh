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

    if [ ! -d "logs/rado-maplesat/log1" ]; then
        mkdir logs/rado-maplesat/log1
    fi

    if [ ! -d "logs/rado-maplesat/sat1" ]; then
        mkdir logs/rado-maplesat/sat1
    fi

    if [ ! -d "logs/rado-maplesat/log2" ]; then
        mkdir logs/rado-maplesat/log2
    fi

    if [ ! -d "logs/rado-maplesat/sat2" ]; then
        mkdir logs/rado-maplesat/sat2
    fi

}

run_generate_clauses() {

    echo "Generating CNF files..."
    python3 code/generate_clauses.py $(( $1 - 1 )) "$2" "$3" "$4"
    python3 code/generate_clauses.py "$1" "$2" "$3" "$4"

}

run_maplesat() {

    sat_file="logs/clauses/cnf_files/clauses_$(( $1 - 1 ))_${2}.${3}.${4}.cnf"
    log_file="logs/clauses/cnf_files/clauses_${1}_${2}.${3}.${4}.cnf"

    if [[ ! -f "$sat_file" || ! -f "$log_file" ]]; then
        echo "CNF file does not exist."
        exit 1
    fi

    flags="-rado-a=$a -rado-b=$b -rado-c=$c"

    echo "Running MapleSAT..."
    solvers/rado-maplesat/simp/maplesat_static $flags "$sat_file" > "logs/rado-maplesat/sat1/sat_$(( $1 - 1 ))_${2}.${3}.${4}.txt"
    solvers/rado-maplesat/simp/maplesat_static $flags "$log_file" > "logs/rado-maplesat/log1/log_${1}_${2}.${3}.${4}.txt"

}

run_rado_maplesat() {

    sat_file="logs/clauses/cnf_files/clauses_$(( $1 - 1 ))_${2}.${3}.${4}.cnf"
    log_file="logs/clauses/cnf_files/clauses_${1}_${2}.${3}.${4}.cnf"

    if [[ ! -f "$sat_file" || ! -f "$log_file" ]]; then
        echo "CNF file does not exist."
        exit 1
    fi

    sat_flags="-rado-a=$a -rado-b=$b -rado-c=$c -rado-diag -rado-phase"
    log_flags="-rado-a=$a -rado-b=$b -rado-c=$c -rado-diag -rado-init=0.05"

    echo "Running Rado-MapleSAT..."
    solvers/rado-maplesat/simp/maplesat_static $sat_flags "$sat_file" > "logs/rado-maplesat/sat2/sat_$(( $1 - 1 ))_${2}.${3}.${4}.txt"
    solvers/rado-maplesat/simp/maplesat_static $log_flags "$log_file" > "logs/rado-maplesat/log2/log_${1}_${2}.${3}.${4}.txt"

}

ensure_directories

result=$1
a=$2
b=$3
c=$4
mode=$5

if [ $# -ne 5 ]; then
    echo "Usage: $0 <result> <a> <b> <c>"
    echo "Modes: generate | maplesat | rado-maplesat"
    exit 1
fi

if [ "$mode" = "generate" ]; then
    run_generate_clauses "$result" "$a" "$b" "$c"
elif [ "$mode" = "maplesat" ]; then
    run_maplesat "$result" "$a" "$b" "$c"
elif [ "$mode" = "rado-maplesat" ]; then
    run_rado_maplesat "$result" "$a" "$b" "$c"
else
    echo ""
fi

echo "Complete."