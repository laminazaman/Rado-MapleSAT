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

    flags="-rado-lambda=$lambda -rado-p=$p -rnd-freq=0"

    echo "Running Rado-MapleSAT..."
    solvers/rado-maplesat/simp/maplesat_static $flags "$sat_file" > "logs/rado-maplesat/sat1/sat_$(( $1 - 1 ))_${2}.${3}.${4}_${lambda}.txt"
    solvers/rado-maplesat/simp/maplesat_static $flags "$log_file" > "logs/rado-maplesat/log1/log_${1}_${2}.${3}.${4}_${lambda}.txt"

}

check() {
    model=$1
    a=$2
    b=$3
    c=$4
    n=${#model[@]}
    
    for ((i=1; i<=n; i++)); do
        for ((j=1; j<=n; j++)); do

            if [[ "${model[$((i - 1))]}" == "${model[$((j - 1))]}" ]]; then
                zc=$((a * i + b * j))
                yb=$((c * j - a * i))
                xa=$((c * j - b * i))
                
                if ((zc % c == 0)) && ((zc / c >= 1 && zc / c <= n)) && [[ "${model[$((zc / c - 1))]}" == "${model[$((i - 1))]}" ]]; then
                    echo "Monochromatic Solution ($i, $j, $((zc / c))) Found"
                    return
                fi
                
                if ((yb % b == 0)) && ((yb / b >= 1 && yb / b <= n)) && [[ "${model[$((yb / b - 1))]}" == "${model[$((i - 1))]}" ]]; then
                    echo "Monochromatic Solution ($i, $((yb / b)), $j) Found"
                    return
                fi
                
                if ((xa % a == 0)) && ((xa / a >= 1 && xa / a <= n)) && [[ "${model[$((xa / a - 1))]}" == "${model[$((i - 1))]}" ]]; then
                    echo "Monochromatic Solution ($((xa / a)), $i, $j) Found"
                    return
                fi
            fi

        done
    done

    echo ""

}

ensure_directories

result=$1
a=$2
b=$3
c=$4
mode=$5

lambda=$6
p=$7

if [ $# -ne 7 ]; then
    echo "Usage: $0 <result> <a> <b> <c> <lambda> <p>"
    echo "Modes: generate | solve | both"
    exit 1
fi

if [ "$mode" = "generate" ]; then
    run_generate_clauses "$result" "$a" "$b" "$c"
elif [ "$mode" = "solve" ]; then
    solve_cnf "$result" "$a" "$b" "$c"
elif [ "$mode" = "both" ]; then
    run_generate_clauses "$result" "$a" "$b" "$c"
    solve_cnf "$result" "$a" "$b" "$c"
else
    echo ""
fi

grep "^s" logs/rado-maplesat/sat1/sat_$(( result - 1 ))_${a}.${b}.${c}_${lambda}.txt
grep "^s" logs/rado-maplesat/log1/log_${result}_${a}.${b}.${c}_${lambda}.txt

echo "Complete."