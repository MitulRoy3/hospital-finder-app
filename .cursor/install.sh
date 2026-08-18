#!/usr/bin/env bash
set -euo pipefail

cd /workspace

echo "==> FinalYear_Project environment install"

if [[ ! -d .venv ]]; then
  echo "Creating Python virtual environment..."
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

python -m pip install --upgrade pip --quiet

if [[ -f backend/requirements.txt ]]; then
  echo "Installing backend Python dependencies..."
  pip install -r backend/requirements.txt --quiet
fi

if [[ -f requirements.txt ]]; then
  echo "Installing Python dependencies from requirements.txt..."
  pip install -r requirements.txt --quiet
fi

if [[ -f frontend/package.json ]]; then
  echo "Installing frontend dependencies..."
  cd frontend
  if [[ -f package-lock.json ]]; then
    npm ci --silent
  else
    npm install --silent
  fi
  cd /workspace
fi

if [[ -f package.json ]]; then
  echo "Installing Node dependencies..."
  if [[ -f package-lock.json ]]; then
    npm ci --silent
  else
    npm install --silent
  fi
fi

if [[ "${PREPARE_OSM_DATA:-0}" == "1" ]]; then
  echo "Preparing OSM road network data (this may take several minutes)..."
  cd backend
  PYTHONPATH=. python scripts/prepare_data.py
  cd /workspace
fi

echo "==> Install complete"
