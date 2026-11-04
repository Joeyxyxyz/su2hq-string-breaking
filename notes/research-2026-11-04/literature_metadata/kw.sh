#!/bin/bash
# usage: kw.sh file.raw.txt pattern [context]
f="$1"; p="$2"; c="${3:-1}"
grep -n -i -E -C "$c" "$p" "$f" | cut -c1-400
