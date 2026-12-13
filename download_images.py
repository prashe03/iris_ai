"""Download a clean, balanced, research-grade Iris flower image dataset from iNaturalist.

Each image belongs to one of the three exact botanical species:
- Iris setosa
- Iris versicolor
- Iris virginica

This image dataset is completely separate from Ronald Fisher's 150-row numerical tabular dataset.
"""

from __future__ import annotations

import csv
import io
import json
import random
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.config import (
    DATA_DIR,
    GALLERY_IMAGES_DIR,
    GALLERY_MANIFEST_PATH,
    IMAGE_MANIFEST_PATH,
    RAW_IMAGES_DIR,
)

TARGET_PER_SPECIES = 150
GALLERY_PER_SPECIES = 3
RANDOM_SEED = 42

TAXON_QUERIES = {
    "setosa": "Iris setosa",
    "versicolor": "Iris versicolor",
    "virginica": "Iris virginica",
}


def fetch_json(url: str, retries: int = 3) -> dict[str, Any]:
    headers = {"User-Agent": "IrisAI-AcademicProject/1.0 (BTech AI-DS Research)"}
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}")


def collect_observations(species_key: str, taxon_name: str, needed: int) -> list[dict[str, Any]]:
    """Collect unique research-grade observation photos matching exact taxon name."""
    candidates: list[dict[str, Any]] = []
    seen_obs: set[int] = set()
    page = 1

    while len(candidates) < needed and page <= 8:
        params = urllib.parse.urlencode(
            {
                "taxon_name": taxon_name,
                "quality_grade": "research",
                "photos": "true",
                "per_page": 50,
                "page": page,
                "order_by": "votes",
            }
        )
        url = f"https://api.inaturalist.org/v1/observations?{params}"
        payload = fetch_json(url)
        results = payload.get("results", [])
        if not results:
            break

        for obs in results:
            obs_id = obs.get("id")
            taxon = obs.get("taxon") or {}
            actual_name = (taxon.get("name") or "").strip().lower()
            if actual_name != taxon_name.lower():
                continue
            if obs_id in seen_obs:
                continue

            photos = obs.get("photos") or []
            if not photos:
                continue

            # Pick first valid photo per observation to prevent duplicate-plant leakage across splits
            photo = photos[0]
            square_url = photo.get("url") or ""
            if "square" not in square_url:
                continue

            medium_url = square_url.replace("square", "medium")
            large_url = square_url.replace("square", "large")
            user_info = obs.get("user") or {}

            seen_obs.add(obs_id)
            candidates.append(
                {
                    "species": species_key,
                    "taxon_name": taxon_name,
                    "observation_id": obs_id,
                    "photo_id": photo.get("id"),
                    "medium_url": medium_url,
                    "large_url": large_url,
                    "license_code": photo.get("license_code") or "CC",
                    "attribution": photo.get("attribution") or user_info.get("login") or "iNaturalist observer",
                    "observation_url": obs.get("uri") or f"https://www.inaturalist.org/observations/{obs_id}",
                }
            )
            if len(candidates) >= needed:
                break

        page += 1
        time.sleep(0.25)

    return candidates


def download_and_validate_image(url: str, dest_path: Path) -> tuple[bool, tuple[int, int]]:
    headers = {"User-Agent": "IrisAI-AcademicProject/1.0"}
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read()
            with Image.open(io.BytesIO(raw)) as im:
                im.verify()
            with Image.open(io.BytesIO(raw)) as im:
                rgb = im.convert("RGB")
                w, h = rgb.size
                if w < 120 or h < 120:
                    return False, (0, 0)
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                rgb.save(dest_path, format="JPEG", quality=90)
                return True, (w, h)
        except Exception:
            if attempt == 2:
                return False, (0, 0)
            time.sleep(0.6 * (attempt + 1))
    return False, (0, 0)


def assign_splits(rows: list[dict[str, Any]], seed: int = RANDOM_SEED) -> list[dict[str, Any]]:
    """Assign stratified 70/15/15 train/val/test splits per species."""
    rng = random.Random(seed)
    by_species: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_species.setdefault(row["species"], []).append(row)

    output: list[dict[str, Any]] = []
    for species_key, items in sorted(by_species.items()):
        rng.shuffle(items)
        n = len(items)
        n_train = int(round(n * 0.70))
        n_val = int(round(n * 0.15))
        for idx, item in enumerate(items):
            if idx < n_train:
                item["split"] = "train"
            elif idx < n_train + n_val:
                item["split"] = "val"
            else:
                item["split"] = "test"
            output.append(item)
    return output


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RAW_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    GALLERY_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    all_candidates: list[dict[str, Any]] = []
    for species_key, taxon_name in TAXON_QUERIES.items():
        print(f"Querying iNaturalist research-grade observations for {taxon_name}...")
        # Fetch extra candidates in case any single URL fails download/validation
        obs_list = collect_observations(species_key, taxon_name, TARGET_PER_SPECIES + 20)
        print(f"  Found {len(obs_list)} candidate observations for {taxon_name}")
        all_candidates.extend(obs_list)

    print("Downloading and validating images...")
    downloaded_by_species: dict[str, list[dict[str, Any]]] = {k: [] for k in TAXON_QUERIES}

    def worker(item: dict[str, Any]) -> tuple[dict[str, Any], bool, tuple[int, int]]:
        filename = f"{item['species']}_{item['observation_id']}.jpg"
        dest = RAW_IMAGES_DIR / item["species"] / filename
        if dest.exists():
            try:
                with Image.open(dest) as im:
                    w, h = im.size
                item["relative_path"] = f"{item['species']}/{filename}"
                return item, True, (w, h)
            except Exception:
                pass
        ok, size = download_and_validate_image(item["medium_url"], dest)
        item["relative_path"] = f"{item['species']}/{filename}"
        return item, ok, size

    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(worker, cand) for cand in all_candidates]
        for fut in as_completed(futures):
            item, ok, size = fut.result()
            if ok and len(downloaded_by_species[item["species"]]) < TARGET_PER_SPECIES:
                item["width"], item["height"] = size
                downloaded_by_species[item["species"]].append(item)

    final_rows: list[dict[str, Any]] = []
    for species_key, items in downloaded_by_species.items():
        print(f"  Verified {len(items)} images for {species_key}")
        final_rows.extend(items[:TARGET_PER_SPECIES])

    final_rows = assign_splits(final_rows)

    fieldnames = [
        "species",
        "taxon_name",
        "split",
        "observation_id",
        "photo_id",
        "relative_path",
        "width",
        "height",
        "license_code",
        "attribution",
        "observation_url",
        "medium_url",
        "large_url",
    ]
    with open(IMAGE_MANIFEST_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(final_rows)

    # Also save 3 clean high-res gallery photos per species for Explore Flowers page
    gallery_manifest: dict[str, list[dict[str, Any]]] = {k: [] for k in TAXON_QUERIES}
    for species_key, items in downloaded_by_species.items():
        # Prefer licensed CC photos first for gallery
        preferred = sorted(
            items,
            key=lambda x: (0 if str(x.get("license_code", "")).startswith("cc") else 1, x["observation_id"]),
        )
        for idx, item in enumerate(preferred[:GALLERY_PER_SPECIES]):
            g_filename = f"{species_key}_gallery_{idx + 1}.jpg"
            g_dest = GALLERY_IMAGES_DIR / species_key / g_filename
            ok, _ = download_and_validate_image(item["large_url"], g_dest)
            if ok:
                gallery_manifest[species_key].append(
                    {
                        "url": f"/static/gallery/{species_key}/{g_filename}",
                        "attribution": item["attribution"],
                        "license_code": item["license_code"],
                        "observation_url": item["observation_url"],
                        "taxon_name": item["taxon_name"],
                    }
                )

    with open(GALLERY_MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(gallery_manifest, f, indent=2)

    print(f"Saved manifest to {IMAGE_MANIFEST_PATH} ({len(final_rows)} total images).")
    print(f"Saved gallery manifest to {GALLERY_MANIFEST_PATH}.")


if __name__ == "__main__":
    main()
