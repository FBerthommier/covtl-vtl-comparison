#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch execution of the 243 "extended Öhman — 9 vowels" items with vtl-synth
(covtl-pipeline). Same conditions as the Öhman-75 campaign: JD3 speaker,
--tvoy 175 ms, --tcons 75 ms, plosives /b/ /d/ /g/ ; extended vowel set:
a e i o u + y E O 2 (French oral vowel system, 9 vowels).
Videos not generated (--no-video): the extended campaign is used for the
locus-equation analysis (wav + tract are enough); video rendering remains
provided by the original Öhman-75 libraries.

Usage: python3 campaign_run_9v.py <start> <end>   # indices in the list of 243
"""
import subprocess
import sys
import time
from pathlib import Path

STAGING = Path("/tmp/campagne9v")
VOY, CONS = "aeiouyEO2", "bdg"
ITEMS = [f"{v1}{c}{v2}" for v1 in VOY for c in CONS for v2 in VOY]  # 243 logatomes

def main():
    a, b = int(sys.argv[1]), int(sys.argv[2])
    STAGING.mkdir(parents=True, exist_ok=True)
    ok_count = 0
    for sampa in ITEMS[a:b]:
        iid = f"{sampa[0]}_{sampa[1]}_{sampa[2]}"
        if ((STAGING / f"{iid}.wav").exists()
                and (STAGING / f"{iid}.tract").exists()):
            ok_count += 1          # incremental resume: already synthesized
            continue
        t0 = time.time()
        try:
            r = subprocess.run(
                ["vtl-synth", "run", sampa, "--phonetic", "--label", iid,
                 "--tvoy", "175", "--tcons", "75", "--no-video",
                 "-o", str(STAGING)],
                capture_output=True, text=True, timeout=170)
            ok = ((STAGING / f"{iid}.wav").exists()
                  and (STAGING / f"{iid}.tract").exists())
            err = "" if ok else (r.stderr or r.stdout)[-260:].replace("\n", " ")
        except subprocess.TimeoutExpired:
            ok, err = False, "timeout"
        if ok:
            ok_count += 1
        print(f"{iid}\t{'OK' if ok else 'FAIL'}\t{time.time()-t0:.1f}s\t{err}",
              flush=True)
    print(f"--- batch {a}:{b} : {ok_count}/{b-a} OK")

if __name__ == "__main__":
    main()
