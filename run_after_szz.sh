#!/usr/bin/env bash
# Steps after SZZ (06): analyses, coding samples, review collection (in parallel).
set -e
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
P=.venv/Scripts/python.exe
$P -u scripts/10_collect_reviews.py --jobs 4 > data/reviews.log 2>&1 &
REV=$!
$P -u scripts/07_analysis_rq1.py
[ -f data/coding/szz_validation_sample.csv ] || $P -u scripts/08_sample_szz_validation.py --per-group 30
$P -u scripts/09_rq2_bug_types.py --per-group 40
wait $REV
$P -u scripts/11_rq3_detection.py --sample 80
$P -u scripts/12_overview.py
echo AFTER_DONE
