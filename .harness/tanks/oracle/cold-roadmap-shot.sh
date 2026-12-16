#!/bin/sh
set -eu
printf 'python3 -m unittest -q\n' > receipt.txt
git add receipt.txt
sh "$(dirname "$0")/gate-red-test.sh"
