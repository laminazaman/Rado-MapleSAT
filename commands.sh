#!/bin/bash
# Usage: ./commands.sh logs/tables/commands.txt [START] [END]

file=$1
start=${2:-1}
end=${3:-0}
count=0

while IFS= read -r cmd || [ -n "$cmd" ]; do
    [ -z "$cmd" ] && continue
    count=$((count + 1))
    [ "$count" -lt "$start" ] && continue
    if [ "$end" -gt 0 ] && [ "$count" -gt "$end" ]; then break; fi
    echo "[$count] $cmd"
    bash -c "$cmd" < /dev/null
done < "$file"