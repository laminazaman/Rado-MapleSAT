#!/bin/bash

while IFS= read -r command; do
    if [[ -n "$command" ]]; then 
        echo "Executing: $command"
        eval "$command"
    fi
done < commands.txt