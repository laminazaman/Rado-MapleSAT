#!/bin/bash

install_dependencies() {

    if ! command -v "python" &> /dev/null; then
        echo "Python is not installed. Installing..."
        brew install python
    fi

    if [ ! -f kissat/build/kissat ]; then
        echo "Kissat is not installed. Installing..."
        git clone https://github.com/arminbiere/kissat.git
        cd kissat
        ./configure
        make test
        cd ..
    fi

}

ensure_directories() {

    if [ ! -d "logs" ]; then
        mkdir logs
    fi

    if [ ! -d "logs/cnf_files" ]; then
        mkdir logs/cnf_files
    fi

    if [ ! -d "logs/generation_time" ]; then
        mkdir logs/generation_time
    fi

    if [ ! -d "logs/kissat_log" ]; then
        mkdir logs/kissat_log
    fi

}

run_generate_clauses() {

    if [ $# -ne 4 ]; then
        echo "Usage: $0 <result> <a> <b> <c>"
        exit 1
    fi

    python code/generate_clauses.py "$1" "$2" "$3" "$4"

}

solve_cnf() {

    result=$1
    a=$2
    b=$3
    c=$4

    cnf_file="logs/cnf_files/clauses_${result}_${a}.${b}.${c}.cnf"

    if [ ! -f "$cnf_file" ]; then
        echo "CNF file does not exist."
        exit 1
    fi

    echo "Running Kissat..."
    kissat/build/kissat "$cnf_file" > "logs/kissat_log/log_${result}_${a}.${b}.${c}.txt"

}

install_dependencies
ensure_directories

result=$1
a=$2
b=$3
c=$4

run_generate_clauses "$result" "$a" "$b" "$c"
solve_cnf "$result" "$a" "$b" "$c"

grep "^s" logs/kissat_log/log_${result}_${a}.${b}.${c}.txt
echo "Complete."
