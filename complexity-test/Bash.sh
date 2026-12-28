set -euo pipefail
REPO_URL="https://github.com/auraecosystem/APLCE.git"
DEST="${APLCE_DIR:-./APLCE}"
SCHEME_RUNNER="${SCHEME_RUNNER:-scheme}"
TEST_FILE="${TEST_FILE:-complexity-test.scm}"

if [ -d "$DEST/.git" ]; then
  git -C "$DEST" fetch --prune origin
  git -C "$DEST" pull --ff-only
else
  git clone --depth 1 "$REPO_URL" "$DEST"
fi

if [ -f "$DEST/$TEST_FILE" ]; then
  "$SCHEME_RUNNER" --script "$DEST/$TEST_FILE"
else
  printf 'missing %s in %s (repo metadata: Aura Programming Languages & Compiler Engineering)\n' "$TEST_FILE" "$DEST" >&2
  exit 1
fi
