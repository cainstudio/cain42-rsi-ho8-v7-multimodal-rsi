#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export PYTHONPATH="$ROOT"
python3 "$ROOT/src/cain_meta_evo_v7/phase1_ho7_forensic_audit.py"
python3 "$ROOT/src/cain_meta_evo_v7/phase_rsi_ho8_confirmatory.py"
python3 "$ROOT/src/cain_meta_evo_v7/phase_rsi_ho8_6gen_eff.py"
python3 "$ROOT/src/cain_meta_evo_v7/phase_rsi_ho8_oos_proxy.py"
python3 "$ROOT/src/cain_meta_evo_v7/phase6_scientist_v7.py"
