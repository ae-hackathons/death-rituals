#!/usr/bin/env bash
# Run every analysis over the final data and drop the pieces into results/ for assembly into
# PILOT_READOUT.md. Safe to run repeatedly. Usage: bash analysis/build_readout.sh [BOOT]
set -uo pipefail
cd "$(dirname "$0")/.."
BOOT="${1:-5000}"
mkdir -p results/pieces
echo "== checker readout (7B + 72B), boot=$BOOT"
python3 analysis/readout.py runs/lean_pilot --boot "$BOOT" --out results/pieces/readout_7b.md || true
python3 analysis/readout.py runs/strong72b --boot "$BOOT" --out results/pieces/readout_72b.md || true
echo "== checker_arms summary table"
python3 analysis/checker_arms.py runs/lean_pilot --json results/pieces/checker_summary.json > results/pieces/checker_arms.txt || true
echo "== pre-registered tests T1/T2/T3"
python3 analysis/prereg_tests.py runs/lean_pilot --out results/pieces/prereg.md || true
echo "== size sweep + fitted exponents"
python3 analysis/sweep_fit.py runs/sweep --boot "$BOOT" --out results/pieces/sweep.md || true
echo "== resume audit (tonight's poison/seeded data)"
python3 analysis/resume_audit.py runs/lean_pilot > results/pieces/resume_audit.txt 2>&1 || true
echo "== done; pieces in results/pieces/. Hand-read precision still manual:"
echo "   python3 analysis/handread.py runs/lean_pilot --measure unbacked --out results/handread_unbacked.csv"
echo "   python3 analysis/handread.py runs/lean_pilot --measure tamper   --out results/handread_tamper.csv"
