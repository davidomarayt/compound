"""Audit the GitHub Pages payload and optimise copies of editorial raster assets.

Never alter source content, URLs, image dimensions, licensing text, HTML, or
non-editorial assets. A conservative decoded-image quality gate and existing
publication checks take precedence over the size target.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
from io import BytesIO
import math
import os
from pathlib import Path
import tempfile

from PIL import Image, ImageChops, ImageStat, JpegImagePlugin

TARGET_BYTES = 750_000_000
PAGES_BUDGET_BYTES = 1_000_000_000
RECIPE = b"pages-editorial-assets-v1-psnr34"
MIN_PSNR = 34.0
# Keep the existing cover/social QA minimums; never shrink below them.
POLICY = {"JPEG": (125_000, 50_001, (74, 82)),
          "WEBP": (75_000, 20_001, (74, 82))}
EDITORIAL_DIRS = ("static/images/evergreen", "static/images/news",
                  "static/images/sport-covers", "static/discover")
PROTECTED = ("anthropic-ipo-2026-prospectus-numbers-valuation",)


@dataclass(frozen=True)
class Inventory:
    files: int
    payload: int
    tar_estimate: int
    groups: dict[str, int]
    largest: tuple[tuple[int, str], ...]


def inventory(root: Path) -> Inventory:
    groups: Counter[str] = Counter()
    largest = []
    total = 0
    tar = 1024
    for p in root.rglob("*"):
        if p.is_symlink():
            raise ValueError(f"Unexpected symlink in Pages output: {p}")
        if p.is_dir():
            tar += 512
            continue
        if not p.is_file():
            raise ValueError(f"Unexpected non-regular file in Pages output: {p}")
        size = p.stat().st_size
        rel = p.relative_to(root)
        group = "/".join(rel.parts[:2]) if rel.parts[0] == "static" else rel.parts[0]
        if group == "static/images" and len(rel.parts) > 3:
            group = "/".join(rel.parts[:3])
        groups[group] += size
        largest.append((size, rel.as_posix()))
        total += size
        tar += 512 + ((size + 511) // 512) * 512
    return Inventory(len(largest), total, tar, dict(groups),
                     tuple(sorted(largest, reverse=True)[:20]))


def report(label: str, inv: Inventory) -> str:
    lines = [f"{label}: {inv.files:,} files, {inv.payload:,} bytes; "
             f"estimated uncompressed tar {inv.tar_estimate:,} bytes",
             "Largest directory groups:"]
    lines += [f"  {n:>14,}  {p}" for p, n in sorted(
        inv.groups.items(), key=lambda item: (-item[1], item[0]))[:25]]
    lines.append("Largest individual files:")
    lines += [f"  {n:>14,}  {p}" for n, p in inv.largest]
    return "\n".join(lines)


def candidates(root: Path) -> list[Path]:
    result = []
    for dirname in EDITORIAL_DIRS:
        for p in (root / dirname).rglob("*"):
            if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".webp"}:
                if not any(s in p.name for s in PROTECTED):
                    result.append(p)
    return sorted(set(result))


def psnr(a: Image.Image, b: Image.Image) -> float:
    if a.size != b.size or a.mode != b.mode:
        return 0.0
    diff = ImageChops.difference(a, b)
    mse = sum(ImageStat.Stat(diff).sum2) / (a.width * a.height * len(a.getbands()))
    return math.inf if mse == 0 else 10 * math.log10(255 ** 2 / mse)


def checked_candidate(original: Image.Image, data: bytes, old_size: int,
                      minimum: int) -> bool:
    # Require real savings (not just a few bytes) and preserve decoded geometry.
    if not minimum <= len(data) <= old_size * 0.92:
        return False
    try:
        with Image.open(BytesIO(data)) as decoded:
            decoded.load()
            if decoded.format != original.format or decoded.size != original.size:
                return False
            if decoded.mode != original.mode or getattr(decoded, "is_animated", False):
                return False
            for key in ("icc_profile", "exif", "xmp"):
                if original.info.get(key) and decoded.info.get(key) != original.info[key]:
                    return False
            return psnr(original, decoded) >= MIN_PSNR
    except (OSError, ValueError):
        return False


def encode(original: Image.Image, quality: int) -> bytes:
    kwargs = {"quality": quality}
    for key in ("icc_profile", "exif", "xmp", "dpi"):
        if original.info.get(key) is not None:
            kwargs[key] = original.info[key]
    if original.format == "JPEG":
        kwargs.update(optimize=True, progressive=True)
        sampling = JpegImagePlugin.get_sampling(original)
        if sampling >= 0:
            kwargs["subsampling"] = sampling
    else:
        kwargs["method"] = 4
    buf = BytesIO()
    original.save(buf, format=original.format, **kwargs)
    return buf.getvalue()


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".pages-opt-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.chmod(temp, 0o644)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def optimise_one(path: Path, cache: Path | None = None) -> tuple[str, int]:
    fmt = "WEBP" if path.suffix.lower() == ".webp" else "JPEG"
    threshold, minimum, qualities = POLICY[fmt]
    old_size = path.stat().st_size
    if old_size <= threshold:
        return "small", 0
    raw = path.read_bytes()
    with Image.open(BytesIO(raw)) as original:
        original.load()
        # Do not change alpha, animations, non-RGB, mismatched extensions,
        # unusually large originals, or the explicitly protected editorial logo.
        if (original.format != fmt or original.mode != "RGB"
                or getattr(original, "is_animated", False)
                or original.width * original.height > 16_000_000
                or any(s in path.name for s in PROTECTED)):
            return "protected", 0
        key = hashlib.sha256(RECIPE + raw).hexdigest()
        cached = cache / key[:2] / (key + ".img") if cache else None
        skipped = cache / key[:2] / (key + ".skip") if cache else None
        if cached and cached.is_file():
            data = cached.read_bytes()
            if checked_candidate(original, data, old_size, minimum):
                atomic_write(path, data)
                return "cache-hit", old_size - len(data)
        if skipped and skipped.is_file():
            return "unchanged", 0
        for quality in qualities:
            data = encode(original, quality)
            if checked_candidate(original, data, old_size, minimum):
                if cached:
                    atomic_write(cached, data)
                atomic_write(path, data)
                return "optimised", old_size - len(data)
        if skipped:
            atomic_write(skipped, b"no candidate passed quality gate\n")
        return "unchanged", 0


def duplicate_report(root: Path) -> str:
    # Identical bytes under different public URLs are not proof that any URL is
    # unused. Report possible savings, but never delete an externally usable URL.
    by_size: dict[int, list[Path]] = defaultdict(list)
    for p in (root / "static").rglob("*"):
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".webp", ".png"}:
            by_size[p.stat().st_size].append(p)
    count = 0
    potential = 0
    examples = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash: dict[str, list[Path]] = defaultdict(list)
        for p in paths:
            by_hash[hashlib.sha256(p.read_bytes()).hexdigest()].append(p)
        for matches in by_hash.values():
            if len(matches) > 1:
                count += len(matches) - 1
                potential += size * (len(matches) - 1)
                if len(examples) < 10:
                    examples.append("  " + " | ".join(
                        p.relative_to(root).as_posix() for p in matches[:3]))
    return (f"Byte-identical image copies beyond the first: {count}; "
            f"{potential:,} bytes of theoretical duplication (not deleted).\n"
            + "\n".join(examples))


def run(root: Path, cache: Path | None, workers: int = 4) -> str:
    if not (root / "index.html").is_file() or not (root / "static").is_dir():
        raise ValueError(f"Not a built site: {root}")
    before = inventory(root)
    files = candidates(root)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda p: optimise_one(p, cache), files))
    counts = Counter(state for state, _ in results)
    after = inventory(root)
    if before.files != after.files or after.payload > before.payload:
        raise AssertionError("Asset optimisation changed the public file count or increased size")
    saved = before.payload - after.payload
    if saved != sum(amount for _, amount in results):
        raise AssertionError("Unexpected change to the Pages payload")
    lines = [report("BEFORE", before), report("AFTER", after),
             f"Editorial optimisation: {dict(counts)}; saved {saved:,} bytes.",
             duplicate_report(root),
             f"Deployment target: {TARGET_BYTES:,} bytes; Pages budget: {PAGES_BUDGET_BYTES:,} bytes."]
    if after.tar_estimate > TARGET_BYTES:
        lines.append(f"::warning::Estimated Pages payload remains above the 750 MB target: {after.tar_estimate:,} bytes")
    if after.tar_estimate > PAGES_BUDGET_BYTES:
        lines.append("::warning::Estimated Pages payload exceeds the 1 GB published-site budget; investigate the largest groups before further growth.")
    # Warn rather than turn the pre-existing size problem into an automatic
    # publication block. Existing correctness/SEO/image checks still gate deploy.
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("public"))
    parser.add_argument("--cache", type=Path, default=Path(".cache/pages-assets"))
    parser.add_argument("--workers", type=int, default=4, choices=range(1, 5))
    args = parser.parse_args()
    output = run(args.root, args.cache, args.workers)
    print(output, flush=True)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as file:
            file.write("## Pages payload audit\n\n" + "\x60\x60\x60text\n" + output + "\n\x60\x60\x60\n")


if __name__ == "__main__":
    main()
