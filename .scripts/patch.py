#!/usr/bin/env python3

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# ==================================================================================
PATCH_DIR = "..\.patches"
HISTORY_FILE = "applied.json"


# ==================================================================================
def timestamp() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


# ==================================================================================
def fileHash(path: Path) -> str:
    sha = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            sha.update(chunk)

    return sha.hexdigest()


# ==================================================================================
def runGit(repo: Path, *args: str):
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )


# ==================================================================================
def loadHistory(path: Path) -> dict:
    if not path.exists():
        return {"patches": {}, "events": []}

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


# ==================================================================================
def saveHistory(path: Path, history: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(".tmp")

    with temporary.open("w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)

    temporary.replace(path)


# ==================================================================================
def applyPatch(
    repo: Path,
    patch: Path,
    history: dict,
    historyPath: Path,
    reverse: bool = False,
) -> bool:
    patch = patch.resolve()

    if not patch.is_file():
        print(f"[ERROR] Patch not found: {patch}")
        return False

    patchHash = fileHash(patch)
    patchName = patch.name

    record = history["patches"].get(patchHash)

    # ------------------------------------------------------------------
    # Check existing application record.
    if not reverse and record and record["status"] == "applied":
        print(f"[SKIP] Already applied: {patchName}")
        return True

    if reverse and (not record or record["status"] != "applied"):
        print(f"[SKIP] Not currently applied: {patchName}")
        return False

    # ------------------------------------------------------------------
    # Verify Git patch applicability.
    args = ["apply", "--check"]

    if reverse:
        args.append("--reverse")

    check = runGit(repo, *args, str(patch))

    if check.returncode != 0:
        print(f"[ERROR] Cannot apply: {patchName}")
        print(check.stderr or check.stdout)
        return False

    # ------------------------------------------------------------------
    # Apply or reverse.
    args = ["apply"]

    if reverse:
        args.append("--reverse")

    result = runGit(repo, *args, str(patch))

    if result.returncode != 0:
        print(f"[ERROR] Failed: {patchName}")
        print(result.stderr or result.stdout)
        return False

    # ------------------------------------------------------------------
    # Update persistent record.
    now = timestamp()

    if not record:
        record = {
            "filename": patchName,
            "sha256": patchHash,
            "repository": str(repo),
            "status": "applied",
            "applied_at": now,
            "reversed_at": None,
        }

        history["patches"][patchHash] = record

    else:
        record.update(
            {
                "filename": patchName,
                "repository": str(repo),
                "status": "reversed" if reverse else "applied",
            }
        )

        if reverse:
            record["reversed_at"] = now
        else:
            record["applied_at"] = now
            record["reversed_at"] = None

    history["events"].append(
        {
            "filename": patchName,
            "sha256": patchHash,
            "repository": str(repo),
            "action": "reversed" if reverse else "applied",
            "timestamp": now,
        }
    )

    # Save after every successful patch.
    saveHistory(historyPath, history)

    print(f"[SUCCESS] {'Reversed' if reverse else 'Applied'}: {patchName}")

    return True


# ==================================================================================
def applyAll(repo: Path) -> int:
    patchDir = repo / PATCH_DIR
    historyPath = patchDir / HISTORY_FILE

    if not patchDir.is_dir():
        print(f"[ERROR] Patch directory not found: {patchDir}")
        return 1

    patches = sorted(
        patchDir.glob("*.patch"),
        key=lambda p: p.name.lower(),
    )

    if not patches:
        print("[INFO] No patch files found.")
        return 0

    history = loadHistory(historyPath)

    print(f"[INFO] Found {len(patches)} patch(es).")
    print(f"[INFO] Repository: {repo}")
    print()

    applied = 0
    skipped = 0
    failed = 0

    for patch in patches:
        patchHash = fileHash(patch)
        record = history["patches"].get(patchHash)

        if record and record["status"] == "applied":
            print(f"[SKIP] Already applied: {patch.name}")
            skipped += 1
            continue

        if applyPatch(repo, patch, history, historyPath):
            applied += 1
        else:
            failed += 1

        print()

    # ------------------------------------------------------------------
    print("=" * 55)
    print("PATCH SUMMARY")
    print("=" * 55)
    print(f"Total:   {len(patches)}")
    print(f"Applied: {applied}")
    print(f"Skipped: {skipped}")
    print(f"Failed:  {failed}")
    print("=" * 55)

    return 1 if failed else 0


# ==================================================================================
def showHistory(repo: Path) -> None:
    historyPath = repo / PATCH_DIR / HISTORY_FILE

    if not historyPath.exists():
        print("[INFO] No patch history found.")
        return

    history = loadHistory(historyPath)

    print(f"Repository: {repo}")
    print()

    for record in history["patches"].values():
        print(f"[{record['status'].upper()}] {record['filename']}")
        print(f"    SHA256: {record['sha256']}")
        print(f"    Applied: {record['applied_at']}")
        print(f"    Reversed: {record['reversed_at']}")
        print()


# ==================================================================================
def main() -> int:
    parser = argparse.ArgumentParser(description="Apply and track Git patches.")

    parser.add_argument(
        "patch",
        type=Path,
        nargs="?",
        help="Specific patch filename (omit for batch mode)",
    )

    parser.add_argument(
        "-r",
        "--repo",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Local Git repository",
    )

    parser.add_argument(
        "--reverse",
        action="store_true",
        help="Reverse a specific applied patch",
    )

    parser.add_argument(
        "--history",
        action="store_true",
        help="Display patch history",
    )

    args = parser.parse_args()

    try:
        repo = args.repo.resolve()

        if not repo.is_dir():
            raise FileNotFoundError(f"Repository not found: {repo}")

        result = runGit(repo, "rev-parse", "--is-inside-work-tree")

        if result.returncode != 0:
            raise RuntimeError(f"Not a Git repository: {repo}")

        if args.history:
            showHistory(repo)
            return 0

        if args.patch is None:
            if args.reverse:
                parser.error("--reverse requires a patch filename.")

            return applyAll(repo)

        patch = args.patch

        if not patch.is_absolute():
            candidate = repo / PATCH_DIR / patch

            if candidate.is_file():
                patch = candidate
            elif not patch.is_file():
                raise FileNotFoundError(f"Patch not found: {patch}")

        historyPath = repo / PATCH_DIR / HISTORY_FILE
        history = loadHistory(historyPath)

        return (
            0
            if applyPatch(
                repo,
                patch,
                history,
                historyPath,
                reverse=args.reverse,
            )
            else 1
        )

    except (OSError, RuntimeError, ValueError, KeyError) as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        return 1


# ==================================================================================
if __name__ == "__main__":
    sys.exit(main())
