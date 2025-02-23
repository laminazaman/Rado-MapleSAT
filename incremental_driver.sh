#!/bin/bash

python_binary=python

install_dependencies() {

    # Check if PySAT was installed to a local virtual environment
    if myenv/bin/python -c "import pysat" &> /dev/null; then
        python_binary=myenv/bin/python
        return
    fi

    if ! python -c "import pysat" &> /dev/null; then
        echo "PySAT is not installed. Installing..."
        pip install python-sat

        # If PySAT did not get globally installed, install to a virtual environment
        if ! python -c "import pysat" &> /dev/null; then
            python -m venv myenv
            myenv/bin/pip install python-sat
            python_binary=myenv/bin/python
        fi
    fi

}

ensure_directories() {

    if [ ! -d "cadical_log" ]; then
        mkdir cadical_log
    fi

    if [ ! -d "cadical_log/log" ]; then
        mkdir cadical_log/log
    fi

    if [ ! -d "cadical_log/sat" ]; then
        mkdir cadical_log/sat
    fi

}

run_rado_solver() {

    echo "Running..."
    $python_binary code/rado_solver.py "$1" "$2" "$3"

}

install_dependencies
ensure_directories

a=$1
b=$2
c=$3

if [ $# -ne 3 ]; then
    echo "Usage: $0 <a> <b> <c>"
    exit 1
fi

run_rado_solver "$a" "$b" "$c"

echo "Complete."
