#!/usr/bin/env bash
# Write CHECKSUMS.sha256: the sha256 of every git-tracked file except itself. results/ is covered
# through results/SHA256SUMS, which is listed here. Run it after the last commit of a hand-off, on
# a clean tree, then commit CHECKSUMS.sha256 on its own. ./verify.sh step 1 checks it.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
if [ "$(git rev-parse --show-toplevel 2>/dev/null || true)" != "$(pwd -P)" ]; then
  echo "checksums.sh: this folder is not the top of its own git repository" >&2; exit 2
fi
if [ -n "$(git status --porcelain -- . ':!CHECKSUMS.sha256')" ]; then
  echo "checksums.sh: commit first, so that the hashes are those of a commit:" >&2
  git status --short -- . ':!CHECKSUMS.sha256' >&2
  exit 2
fi
out="$(mktemp CHECKSUMS.sha256.XXXXXX)"
trap 'rm -f "$out"' EXIT
{
  echo "# sha256 of every git-tracked file except this one; results/ is covered by results/SHA256SUMS, listed here."
  echo "# Check: sha256sum -c CHECKSUMS.sha256   or   ./verify.sh"
  git ls-files -z | grep -zv -e '^CHECKSUMS\.sha256$' -e '^results/' | LC_ALL=C sort -z | xargs -0 -r sha256sum
  sha256sum results/SHA256SUMS
} > "$out"
chmod 644 "$out"
mv "$out" CHECKSUMS.sha256
trap - EXIT
echo "CHECKSUMS.sha256: $(grep -vc '^#' CHECKSUMS.sha256) files"
