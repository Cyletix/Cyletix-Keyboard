"""Build a reproducible, document-isolated, uniform random window Sample Bank.

Purpose
-------
Scan large JSONL corpora once, then stop touching the multi-GB source during
keyboard-layout search.

For each corpus:
1. Hash each cleaned document to assign it to train/validation/test.
2. Count all possible fixed-length letter windows in each split.
3. Draw unique global window indices uniformly without replacement.
4. Scan the source a second time and materialize exactly those windows.

Therefore, within each split, every legal fixed-length window has the same
selection probability. Train/validation/test are isolated at document level.

Python 3.10+, numpy only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

VERSION = "cyime-sample-bank-v1.0"
LETTERS = re.compile(r"[a-z]+")
ALPHABET = "abcdefghijklmnopqrstuvwxyz"
C2I = {c:i for i,c in enumerate(ALPHABET)}


def atomic_json(path: Path, obj) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def clean_letters(raw: str) -> str:
    # Current motor model optimizes letters only. Removing separators makes the
    # sampling target explicit: contiguous windows in the cleaned letter stream.
    return "".join(LETTERS.findall(raw.lower()))


def doc_split(clean: str) -> str:
    # Document-level deterministic split: 70% train, 20% validation, 10% test.
    # A document can never contribute windows to more than one split.
    x = int(hashlib.sha256(clean.encode("utf-8")).hexdigest()[:16], 16) % 10
    if x < 7:
        return "train"
    if x < 9:
        return "validation"
    return "test"


def iter_jsonl(path: Path, field: str):
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
                raw = str(obj[field])
            except Exception as exc:
                raise RuntimeError(f"{path}:{line_no}: cannot read field {field!r}: {exc}") from exc
            yield line_no, raw


def floyd_sample(n: int, k: int, seed: int) -> np.ndarray:
    """Exactly k unique uniform integers from range(n), O(k) memory."""
    if k < 0 or k > n:
        raise ValueError(f"cannot sample k={k} from n={n}")
    if k == 0:
        return np.empty(0, dtype=np.int64)
    rng = np.random.default_rng(seed)
    selected = set()
    # Floyd's algorithm.
    for j in range(n - k, n):
        t = int(rng.integers(0, j + 1))
        selected.add(j if t in selected else t)
    a = np.fromiter(selected, dtype=np.int64, count=k)
    a.sort()
    return a


def encode_window(s: str) -> np.ndarray:
    return np.fromiter((C2I[c] for c in s), dtype=np.uint8, count=len(s))


def first_pass(path: Path, field: str, window: int, progress_seconds: float):
    totals = {"train": 0, "validation": 0, "test": 0}
    docs = {"train": 0, "validation": 0, "test": 0}
    chars = {"train": 0, "validation": 0, "test": 0}
    seen = set()
    duplicate_docs = 0
    last = time.monotonic()
    lines = 0

    for line_no, raw in iter_jsonl(path, field):
        lines = line_no
        clean = clean_letters(raw)
        if not clean:
            continue
        digest = hashlib.sha256(clean.encode("utf-8")).digest()
        if digest in seen:
            duplicate_docs += 1
            continue
        seen.add(digest)
        split = doc_split(clean)
        docs[split] += 1
        chars[split] += len(clean)
        totals[split] += max(0, len(clean) - window + 1)

        now = time.monotonic()
        if now - last >= progress_seconds:
            print(
                f"[count] {path.name}: lines={line_no:,} unique_docs={len(seen):,} "
                f"windows train/val/test={totals['train']:,}/"
                f"{totals['validation']:,}/{totals['test']:,}",
                flush=True
            )
            last = now

    return {
        "lines": lines,
        "unique_docs": len(seen),
        "duplicate_docs": duplicate_docs,
        "docs": docs,
        "chars": chars,
        "windows": totals,
    }


def materialize(
    path: Path,
    field: str,
    window: int,
    selected: dict[str, np.ndarray],
    progress_seconds: float,
):
    out = {
        split: np.empty((len(indices), window), dtype=np.uint8)
        for split, indices in selected.items()
    }
    cursor = {s: 0 for s in selected}
    base = {s: 0 for s in selected}
    seen = set()
    last = time.monotonic()

    for line_no, raw in iter_jsonl(path, field):
        clean = clean_letters(raw)
        if not clean:
            continue
        digest = hashlib.sha256(clean.encode("utf-8")).digest()
        if digest in seen:
            continue
        seen.add(digest)
        split = doc_split(clean)
        wcount = max(0, len(clean) - window + 1)
        if wcount <= 0:
            continue

        idxs = selected[split]
        p = cursor[split]
        b = base[split]
        end = b + wcount

        while p < len(idxs) and int(idxs[p]) < end:
            local_start = int(idxs[p]) - b
            out[split][p] = encode_window(clean[local_start:local_start + window])
            p += 1

        cursor[split] = p
        base[split] = end

        now = time.monotonic()
        if now - last >= progress_seconds:
            print(
                f"[materialize] {path.name}: line={line_no:,} "
                f"filled train/val/test="
                f"{cursor['train']:,}/{cursor['validation']:,}/{cursor['test']:,}",
                flush=True
            )
            last = now

    for split, a in out.items():
        if cursor[split] != len(a):
            raise RuntimeError(
                f"{path.name} {split}: filled {cursor[split]} but expected {len(a)}; "
                "source changed between passes?"
            )
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--window", type=int, default=32)
    ap.add_argument("--train-windows", type=int, default=100000)
    ap.add_argument("--validation-windows", type=int, default=40000)
    ap.add_argument("--test-windows", type=int, default=40000)
    ap.add_argument("--seed", type=int, default=20260925)
    ap.add_argument("--progress-seconds", type=float, default=15.0)
    args = ap.parse_args()

    if args.window < 2:
        ap.error("--window must be >=2")

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    corpora = cfg.get("corpora", [])
    if not corpora:
        ap.error("config has no corpora")

    data_dir = args.data_dir.resolve()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = output.with_suffix(".manifest.json")

    if output.exists() and manifest_path.exists():
        print("Sample bank already exists:", output)
        print("Delete both bank and manifest only if you intentionally want to rebuild.")
        return

    arrays = {}
    manifest = {
        "version": VERSION,
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "window": args.window,
        "seed": args.seed,
        "split": {"train": 0.7, "validation": 0.2, "test": 0.1},
        "requested_windows": {
            "train": args.train_windows,
            "validation": args.validation_windows,
            "test": args.test_windows,
        },
        "corpora": {},
    }

    for ci, spec in enumerate(corpora):
        name = str(spec["name"])
        p = Path(spec["path"])
        if not p.is_absolute():
            p = data_dir / p
        p = p.resolve()
        field = str(spec["field"])
        if not p.exists():
            raise FileNotFoundError(f"{name}: {p}")

        print(f"\n=== {name}: first pass over {p.name} ===", flush=True)
        stats = first_pass(p, field, args.window, args.progress_seconds)

        selected = {}
        for si, split in enumerate(("train", "validation", "test")):
            requested = {
                "train": args.train_windows,
                "validation": args.validation_windows,
                "test": args.test_windows,
            }[split]
            total = int(stats["windows"][split])
            k = min(requested, total)
            if k < requested:
                print(f"WARNING {name}/{split}: only {total:,} windows exist; taking all.")
            selected[split] = floyd_sample(
                total, k, args.seed + ci * 1000 + si * 101
            )

        print(f"=== {name}: second pass / materialize ===", flush=True)
        mats = materialize(p, field, args.window, selected, args.progress_seconds)

        for split, a in mats.items():
            arrays[f"{name}_{split}"] = a

        manifest["corpora"][name] = {
            "path": str(p),
            "bytes": p.stat().st_size,
            "mtime_ns": p.stat().st_mtime_ns,
            "field": field,
            **stats,
            "sampled": {s: int(len(a)) for s, a in mats.items()},
        }

    tmp = output.with_suffix(output.suffix + ".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f, **arrays)
    os.replace(tmp, output)

    manifest["bank_bytes"] = output.stat().st_size
    h = hashlib.sha256()
    with output.open("rb") as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    manifest["bank_sha256"] = h.hexdigest()
    atomic_json(manifest_path, manifest)

    print("\nDONE")
    print("Bank:", output)
    print("Manifest:", manifest_path)
    for name, info in manifest["corpora"].items():
        print(name, "sampled", info["sampled"])


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("ERROR:", exc, file=sys.stderr)
        sys.exit(1)
