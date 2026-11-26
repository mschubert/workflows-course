#!/usr/bin/bash

file="$1"

if [[ $file == *.tsv ]]; then
	sed "s/\t/,/g" "$file"  > "${file%.tsv}.csv"
	echo "Done!"
else
	echo "Error: Expected a .tsv file, got '$file'" >&2
	exit 1
fi
