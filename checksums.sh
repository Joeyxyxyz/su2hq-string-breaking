#!/usr/bin/env bash
# Write CHECKSUMS.sha256: sha256 of every git-tracked file except itself and results/ (results/SHA256SUMS
# covers those). Run after the last commit of a hand-off, then commit CHECKSUMS.sha256 on its own.
# ./verify.sh step 1 checks it.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
{
  echo "# sha256 of every git-tracked file except this one and results/ (see results/SHA256SUMS)."
  echo "# Check: sha256sum -c CHECKSUMS.sha256   or   ./verify.sh"
  git ls-files -z | grep -zv -e '^CHECKSUMS\.sha256$' -e '^results/' | LC_ALL=C sort -z | xargs -0 sha256sum
} > CHECKSUMS.sha256
echo "CHECKSUMS.sha256: $(grep -vc '^#' CHECKSUMS.sha256) files"
