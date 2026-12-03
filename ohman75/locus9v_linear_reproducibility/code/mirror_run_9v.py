#!/usr/bin/env python3
# -*- coding: utf-8 -*-
""""Extended Öhman — 9 vowels" mirror: 243 V1CV2 items with the classic
VocalTractLab chain (vtl-pipeline: .seg → .ges → .tract → .wav),
exactly the same phonetic inputs (SAMPA a e i o u y E O 2 × b/d/g)
and the same phone durations as the extended covtl campaign
(V1 175 ms, C 75 ms, V2 175 ms, 50 ms initial/final silences).

Usage: python3 mirror_run_9v.py <start> <end>   # indices in the list of 243
"""
import sys
from pathlib import Path

from vtl_pipeline.core.seg import write_seg_file
from vtl_pipeline.vtl.api import VtlApi

STAGING = Path("/tmp/mirror9v")
VOY, CONS = "aeiouyEO2", "bdg"
IDS = [f"{v1}_{c}_{v2}" for v1 in VOY for c in CONS for v2 in VOY]
DUR_V, DUR_C = 0.175, 0.075  # same durations as the extended covtl campaign

def main():
    a, b = int(sys.argv[1]), int(sys.argv[2])
    STAGING.mkdir(parents=True, exist_ok=True)
    vtl = VtlApi()
    ok = 0
    try:
        for iid in IDS[a:b]:
            if ((STAGING / f"{iid}.wav").exists()
                    and (STAGING / f"{iid}.tract").exists()):
                ok += 1          # incremental resume: already synthesized
                continue
            v1, c, v2 = iid.split("_")
            seg = STAGING / f"{iid}.seg"
            write_seg_file(seg, [v1, c, v2], [DUR_V, DUR_C, DUR_V])
            try:
                vtl.segment_to_gestural_score(seg, STAGING / f"{iid}.ges")
                vtl.gestural_to_tract(STAGING / f"{iid}.ges",
                                      STAGING / f"{iid}.tract")
                vtl.tract_to_audio(STAGING / f"{iid}.tract", STAGING / f"{iid}.wav")
                ok += 1
                print(f"{iid}\tOK", flush=True)
            except Exception as exc:
                print(f"{iid}\tFAIL\t{exc}", flush=True)
    finally:
        vtl.close()
    print(f"--- batch {a}:{b} : {ok}/{b-a} OK (audio+tract)")

if __name__ == "__main__":
    main()
