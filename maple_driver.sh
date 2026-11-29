#!/bin/bash

install_dependencies() {

    if [ ! -f solvers/maplesat/simp/maplesat_static ]; then
        echo "MapleSAT is not installed. Installing..."
        cd solvers
        git clone https://github.com/curtisbright/maplesat.git
        cd maplesat
        # remove --static from template.mk
        make
        cd ../..
    fi

}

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

    if [ ! -d "logs/maplesat" ]; then
        mkdir logs/maplesat
    fi

    if [ ! -d "logs/maplesat/log1" ]; then
        mkdir logs/maplesat/log1
    fi

    if [ ! -d "logs/maplesat/sat1" ]; then
        mkdir logs/maplesat/sat1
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

    echo "Running MapleSAT..."
    solvers/maplesat/simp/maplesat_static "$sat_file" > "logs/maplesat/sat1/sat_$(( $1 - 1 ))_${2}.${3}.${4}.txt"
    solvers/maplesat/simp/maplesat_static "$log_file" > "logs/maplesat/log1/log_${1}_${2}.${3}.${4}.txt"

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
install_dependencies

result=$1
a=$2
b=$3
c=$4
mode=$5

if [ $# -ne 5 ]; then
    echo "Usage: $0 <result> <a> <b> <c> <mode>"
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

grep "^s" logs/maplesat/sat1/sat_$(( result - 1 ))_${a}.${b}.${c}.txt
grep "^s" logs/maplesat/log1/log_${result}_${a}.${b}.${c}.txt

echo "Complete."