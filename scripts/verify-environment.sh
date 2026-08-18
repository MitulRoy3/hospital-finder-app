#!/usr/bin/env bash
set -euo pipefail

cd /workspace

echo "=== Environment Verification ==="
echo

pass=0
fail=0

check() {
  local name="$1"
  shift
  if "$@" >/dev/null 2>&1; then
    echo "  PASS  $name"
    pass=$((pass + 1))
  else
    echo "  FAIL  $name"
    fail=$((fail + 1))
  fi
}

echo "Tool versions:"
echo "  git:    $(git --version)"
echo "  python: $(python3 --version)"
echo "  node:   $(node --version)"
echo "  npm:    $(npm --version)"
echo

echo "Checks:"
check "git repository" git rev-parse --is-inside-work-tree
check "python3 available" python3 -c "import sys"
check "node available" node -e "process.exit(0)"
check "npm available" npm --version
check "python venv exists" test -d .venv
check "venv python works" bash -c 'source .venv/bin/activate && python -c "import sys; assert sys.prefix.endswith(\".venv\")"'

echo
echo "Python smoke test:"
source .venv/bin/activate
result=$(python -c "print('hello-from-python')")
if [[ "$result" == "hello-from-python" ]]; then
  echo "  PASS  Python execution"
  pass=$((pass + 1))
else
  echo "  FAIL  Python execution"
  fail=$((fail + 1))
fi

echo
echo "Node smoke test:"
result=$(node -e "console.log('hello-from-node')")
if [[ "$result" == "hello-from-node" ]]; then
  echo "  PASS  Node execution"
  pass=$((pass + 1))
else
  echo "  FAIL  Node execution"
  fail=$((fail + 1))
fi

echo
echo "=== Results: $pass passed, $fail failed ==="

if [[ $fail -gt 0 ]]; then
  exit 1
fi
