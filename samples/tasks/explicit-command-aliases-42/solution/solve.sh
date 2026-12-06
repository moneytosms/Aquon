#!/usr/bin/env bash
set -eu
here="$(cd -- "$(dirname -- "$0")" && pwd)"
cd "${REPO_DIR:-/app}"
git apply "$here/reference.patch"
