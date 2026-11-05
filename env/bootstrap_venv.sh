#!/usr/bin/env bash
# Create the project venv without sudo and install the hash-pinned lock.
#
# Why this exists: on Ubuntu 26.04 the system python3 (3.14) ships without pip and without
# ensurepip unless the python3.14-venv package is installed (which needs sudo), and PEP 668 blocks
# `pip install` into the system interpreter. So `python3 -m venv .venv` fails and the bundle's
# original `pip install -U qiskit ...` cannot work. Instead:
#   1. python3 -m venv --without-pip .venv            (needs only the stdlib venv module)
#   2. fetch the pinned pip wheel from PyPI and check its sha256 before using it
#   3. install pip from that wheel into the venv, then
#   4. pip install --require-hashes --only-binary=:all: -r env/requirements.lock.txt
# Nothing outside the venv and .cache/ is written; no sudo, no system packages.
#
#   env/bootstrap_venv.sh            (idempotent; re-run to repair)
#   PYTHON=python3.14 env/bootstrap_venv.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="${VENV:-$ROOT/.venv}"
PYTHON="${PYTHON:-python3}"
LOCK="$ROOT/env/requirements.lock.txt"
PIP_WHEEL="pip-26.3-py3-none-any.whl"
PIP_URL="https://files.pythonhosted.org/packages/07/25/ee8c38ae72d66b844ce8eb9711ba905dba21ca1a8a0c960057c41cd23337/$PIP_WHEEL"
PIP_SHA256="f3b60b20ffaadd4415ed7957212a38ac63fa4c5fa375bd0f4a797777940fad13"
CACHE="$ROOT/.cache/wheels"

if [ "$(uname -m)" != x86_64 ] || [ "$(uname -s)" != Linux ]; then
  echo "bootstrap: the lock is for CPython 3.14 on Linux x86_64; this machine is $(uname -s) $(uname -m)." >&2
  exit 2
fi
ver="$("$PYTHON" -I -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
if [ "$ver" != "3.14" ]; then
  echo "bootstrap: the lock is for CPython 3.14 (linux x86_64); $PYTHON is $ver. Set PYTHON=python3.14." >&2
  exit 2
fi

if [ ! -x "$VENV/bin/python" ]; then
  "$PYTHON" -I -m venv --without-pip "$VENV"
fi

if ! "$VENV/bin/python" -I -m pip --version >/dev/null 2>&1; then
  mkdir -p "$CACHE"
  if [ ! -f "$CACHE/$PIP_WHEEL" ] || [ "$(sha256sum "$CACHE/$PIP_WHEEL" | cut -d' ' -f1)" != "$PIP_SHA256" ]; then
    "$PYTHON" -I -c 'import sys, urllib.request; open(sys.argv[2], "wb").write(urllib.request.urlopen(sys.argv[1], timeout=120).read())' \
      "$PIP_URL" "$CACHE/$PIP_WHEEL.part"
    got="$(sha256sum "$CACHE/$PIP_WHEEL.part" | cut -d' ' -f1)"
    if [ "$got" != "$PIP_SHA256" ]; then
      echo "bootstrap: $PIP_WHEEL sha256 $got does not match the pin $PIP_SHA256; refusing to use it" >&2
      rm -f "$CACHE/$PIP_WHEEL.part"; exit 3
    fi
    mv "$CACHE/$PIP_WHEEL.part" "$CACHE/$PIP_WHEEL"
  fi
  # pip runs from inside its own (hash-checked) wheel to install itself; -I would hide the wheel from sys.path
  "$VENV/bin/python" -E -s "$CACHE/$PIP_WHEEL/pip" install --disable-pip-version-check --no-cache-dir --no-index --no-deps -q "$CACHE/$PIP_WHEEL"
fi

"$VENV/bin/python" -I -m pip install --disable-pip-version-check --no-cache-dir -q --require-hashes --only-binary=:all: -r "$LOCK"
"$VENV/bin/python" -I -m pip check
echo "bootstrap: $VENV ready ($("$VENV/bin/python" -I -c 'import sys; print(sys.version.split()[0])'), $(grep -c -- '--hash=sha256' "$LOCK") hash-pinned files)"
