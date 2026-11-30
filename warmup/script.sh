#!/bin/bash
if [ -z "$1" ]; then
    echo "usage: $0 filename"
    exit 1
fi

echo "you gave me the file: $1"


FILE="$1"
LINES=$(wc -l < "$FILE")
echo "$FILE has $LINES lines"

for FILE in "$@"; do
    LINES=$(wc -l < "$FILE")
    echo "$FILE has $LINES lines"
done
