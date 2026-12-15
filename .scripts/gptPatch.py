#!/usr/bin/env python3

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ==================================================================================
C_PATCH_DIR = ".patches"
C_HISTORY_FILE = "applied.json"
C_BACKUP_DIR = ".backups"
C_MANIFEST_FILE = "manifest.json"


# ==================================================================================
def timestamp() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


# ==================================================================================
def fileHash(*paths: Path) -> str:
    sha = hashlib.sha256()

    for path in paths:
        sha.update(path.name.encode("utf-8"))
        sha.update(path.read_bytes())

    return sha.hexdigest()


# ==================================================================================
def loadJson(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object: {path}")

    return data


# ==================================================================================
def saveJson(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(path.suffix + ".tmp")

    with temporary.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
        file.write("\n")

    temporary.replace(path)


# ==================================================================================
def loadHistory(path: Path) -> dict:
    if not path.exists():
        return {"patches": {}, "events": []}

    history = loadJson(path)

    history.setdefault("patches", {})
    history.setdefault("events", [])

    if not isinstance(history["patches"], dict):
        raise ValueError("Invalid patch history: 'patches' must be an object.")

    if not isinstance(history["events"], list):
        raise ValueError("Invalid patch history: 'events' must be an array.")

    return history


# ==================================================================================
def resolvePatchPath(repo: Path, patch: Path) -> Path:
    if not patch.is_absolute():
        candidates = (
            repo / patch,
            repo / C_PATCH_DIR / patch,
        )

        patch = next(
            (candidate for candidate in candidates if candidate.exists()),
            candidates[0],
        )

    patch = patch.resolve()

    if patch.is_dir():
        patch = patch / C_MANIFEST_FILE

    if not patch.is_file():
        raise FileNotFoundError(f"Patch manifest not found: {patch}")

    if patch.name != C_MANIFEST_FILE:
        raise ValueError(f"Expected {C_MANIFEST_FILE}: {patch}")

    return patch


# ==================================================================================
def loadPatch(manifestPath: Path, repo: Path) -> tuple[dict, dict, Path]:
    manifest = loadJson(manifestPath)

    patchFile = manifest.get("files")

    if not isinstance(patchFile, str) or not patchFile:
        raise ValueError("Manifest must define a 'files' JSON filename.")

    patchPath = (manifestPath.parent / patchFile).resolve()

    if not patchPath.is_relative_to(manifestPath.parent.resolve()):
        raise ValueError("Patch data path escapes the patch directory.")

    if not patchPath.is_file():
        raise FileNotFoundError(f"Patch data not found: {patchPath}")

    patchData = loadJson(patchPath)
    files = patchData.get("files")
    targets = manifest.get("targets")

    if not isinstance(files, dict):
        raise ValueError("Patch data must contain a 'files' object.")

    if not isinstance(targets, list) or not targets:
        raise ValueError("Manifest must contain a non-empty 'targets' array.")

    if len(targets) != len(set(targets)):
        raise ValueError("Manifest contains duplicate targets.")

    if set(targets) != set(files):
        missing = set(targets) - set(files)
        unexpected = set(files) - set(targets)

        raise ValueError(
            f"Manifest and patch data do not match. "
            f"Missing: {sorted(missing)}; "
            f"Unexpected: {sorted(unexpected)}"
        )

    preparedFiles: dict[Path, str] = {}

    for target in targets:
        if not isinstance(target, str) or not target:
            raise ValueError("Every target must be a non-empty string.")

        relativePath = Path(target)

        if relativePath.is_absolute() or ".." in relativePath.parts:
            raise ValueError(f"Invalid target path: {target}")

        if not relativePath.parts or relativePath.parts[0] != "src":
            raise ValueError(f"Target must be inside src/: {target}")

        destination = (repo / relativePath).resolve()
        source = files[target]

        if not destination.is_relative_to((repo / "src").resolve()):
            raise ValueError(f"Target escapes src/: {target}")

        if isinstance(source, list):
            if not all(isinstance(line, str) for line in source):
                raise ValueError(f"Invalid source lines for: {target}")

            content = "\n".join(source) + "\n"

        elif isinstance(source, str):
            content = source

            if content and not content.endswith("\n"):
                content += "\n"

        else:
            raise ValueError(
                f"File content must be a string or an array of strings: {target}"
            )

        preparedFiles[destination] = content

    return manifest, preparedFiles, patchPath


# ==================================================================================
def backupFiles(
    repo: Path,
    backupPath: Path,
    targets: list[Path],
) -> list[str]:
    if backupPath.exists():
        shutil.rmtree(backupPath)

    backupPath.mkdir(parents=True, exist_ok=True)

    createdFiles: list[str] = []

    for target in targets:
        relativePath = target.relative_to(repo)
        backupFile = backupPath / relativePath

        if not target.exists():
            createdFiles.append(relativePath.as_posix())
            continue

        if not target.is_file():
            raise ValueError(f"Target is not a regular file: {target}")

        backupFile.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, backupFile)

    return createdFiles


# ==================================================================================
def restoreFiles(
    repo: Path,
    backupPath: Path,
    targets: list[str],
    createdFiles: list[str],
) -> None:
    created = set(createdFiles)

    for target in targets:
        relativePath = Path(target)
        destination = (repo / relativePath).resolve()

        if not destination.is_relative_to((repo / "src").resolve()):
            raise ValueError(f"Invalid restore target: {target}")

        if target in created:
            if destination.exists():
                destination.unlink()

            continue

        backupFile = backupPath / relativePath

        if not backupFile.is_file():
            raise FileNotFoundError(f"Backup file not found: {backupFile}")

        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(backupFile, destination)


# ==================================================================================
def writeFiles(files: dict[Path, str]) -> None:
    written: list[Path] = []

    try:
        for target, content in files.items():
            target.parent.mkdir(parents=True, exist_ok=True)

            temporary = target.with_suffix(target.suffix + ".tmp")
            temporary.write_text(content, encoding="utf-8", newline="\n")
            temporary.replace(target)

            written.append(target)

    except Exception:
        for target in reversed(written):
            if target.exists():
                target.unlink()

        raise


# ==================================================================================
def applyPatch(
    repo: Path,
    manifestPath: Path,
    history: dict,
    historyPath: Path,
    dryRun: bool = False,
) -> bool:
    manifestPath = resolvePatchPath(repo, manifestPath)
    manifest, files, patchPath = loadPatch(manifestPath, repo)

    patchHash = fileHash(manifestPath, patchPath)
    patchName = manifest.get("name", manifestPath.parent.name)
    phase = manifest.get("phase", manifestPath.parent.name)

    record = history["patches"].get(patchHash)

    if record and record["status"] == "applied":
        print(f"[SKIP] Already applied: {patchName}/{phase}")
        return True

    targets = list(files.keys())
    backupPath = repo / C_PATCH_DIR / C_BACKUP_DIR / patchHash

    print(f"[INFO] Patch: {patchName}")
    print(f"[INFO] Phase: {phase}")

    for target in targets:
        print(f"[FILE] {target.relative_to(repo)}")

    if dryRun:
        print("[DRY RUN] No files were modified.")
        return True

    createdFiles = backupFiles(repo, backupPath, targets)

    try:
        writeFiles(files)

    except Exception:
        restoreFiles(
            repo,
            backupPath,
            [target.relative_to(repo).as_posix() for target in targets],
            createdFiles,
        )
        raise

    now = timestamp()

    history["patches"][patchHash] = {
        "name": patchName,
        "phase": phase,
        "sha256": patchHash,
        "manifest": manifestPath.relative_to(repo).as_posix(),
        "repository": str(repo),
        "status": "applied",
        "applied_at": now,
        "reversed_at": None,
        "backup": backupPath.relative_to(repo).as_posix(),
        "created_files": createdFiles,
        "targets": [target.relative_to(repo).as_posix() for target in targets],
    }

    history["events"].append(
        {
            "name": patchName,
            "phase": phase,
            "sha256": patchHash,
            "action": "applied",
            "timestamp": now,
        }
    )

    saveJson(historyPath, history)

    print(f"[SUCCESS] Applied: {patchName}/{phase}")

    return True


# ==================================================================================
def reversePatch(
    repo: Path,
    manifestPath: Path,
    history: dict,
    historyPath: Path,
) -> bool:
    manifestPath = resolvePatchPath(repo, manifestPath)
    manifest, _, patchPath = loadPatch(manifestPath, repo)

    patchHash = fileHash(manifestPath, patchPath)
    record = history["patches"].get(patchHash)

    if not record or record["status"] != "applied":
        print("[SKIP] Patch is not currently applied.")
        return False

    backupPath = repo / record["backup"]

    restoreFiles(
        repo,
        backupPath,
        record["targets"],
        record["created_files"],
    )

    now = timestamp()

    record["status"] = "reversed"
    record["reversed_at"] = now

    history["events"].append(
        {
            "name": record["name"],
            "phase": record["phase"],
            "sha256": patchHash,
            "action": "reversed",
            "timestamp": now,
        }
    )

    saveJson(historyPath, history)

    print(f"[SUCCESS] Reversed: {record['name']}/{record['phase']}")

    return True


# ==================================================================================
def discoverPatches(patchDir: Path) -> list[Path]:
    return sorted(
        (
            path
            for path in patchDir.rglob(C_MANIFEST_FILE)
            if C_BACKUP_DIR not in path.parts
        ),
        key=lambda path: str(path).lower(),
    )


# ==================================================================================
def applyAll(
    repo: Path,
    history: dict,
    historyPath: Path,
    dryRun: bool = False,
) -> int:
    patchDir = repo / C_PATCH_DIR

    if not patchDir.is_dir():
        print(f"[ERROR] Patch directory not found: {patchDir}")
        return 1

    manifests = discoverPatches(patchDir)

    if not manifests:
        print("[INFO] No JSON patch manifests found.")
        return 0

    applied = 0
    skipped = 0
    failed = 0

    print(f"[INFO] Found {len(manifests)} patch manifest(s).")
    print(f"[INFO] Repository: {repo}")
    print()

    for manifestPath in manifests:
        try:
            if applyPatch(
                repo,
                manifestPath,
                history,
                historyPath,
                dryRun,
            ):
                applied += 1
            else:
                skipped += 1

        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"[ERROR] {manifestPath}: {error}")
            failed += 1

        print()

    print("=" * 55)
    print("PATCH SUMMARY")
    print("=" * 55)
    print(f"Total:   {len(manifests)}")
    print(f"Applied: {applied}")
    print(f"Skipped: {skipped}")
    print(f"Failed:  {failed}")
    print("=" * 55)

    return 1 if failed else 0


# ==================================================================================
def showHistory(history: dict) -> None:
    if not history["patches"]:
        print("[INFO] No patch history found.")
        return

    for record in history["patches"].values():
        print(f"[{record['status'].upper()}] {record['name']}/{record['phase']}")
        print(f"    SHA256: {record['sha256']}")
        print(f"    Applied: {record['applied_at']}")
        print(f"    Reversed: {record['reversed_at']}")
        print()


# ==================================================================================
def main() -> int:
    parser = argparse.ArgumentParser(
        description="Apply and manage JSON-based source patches."
    )

    parser.add_argument(
        "patch",
        type=Path,
        nargs="?",
        help="Patch directory or manifest.json. Omit for batch mode.",
    )

    parser.add_argument(
        "-r",
        "--repo",
        type=Path,
        default=(
            Path(__file__).resolve().parent
            if (Path(__file__).resolve().parent / ".git").exists()
            else Path(__file__).resolve().parent.parent
        ),
        help="Local Git repository.",
    )

    parser.add_argument(
        "--reverse",
        action="store_true",
        help="Restore files from the backup of an applied patch.",
    )

    parser.add_argument(
        "--history",
        action="store_true",
        help="Display patch history.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview without modifying files.",
    )

    args = parser.parse_args()

    try:
        repo = args.repo.resolve()

        if not repo.is_dir():
            raise FileNotFoundError(f"Repository not found: {repo}")

        if not (repo / ".git").exists():
            raise RuntimeError(f"Not a Git repository: {repo}")

        patchDir = repo / C_PATCH_DIR
        historyPath = patchDir / C_HISTORY_FILE
        history = loadHistory(historyPath)

        if args.history:
            showHistory(history)
            return 0

        if args.patch is None:
            if args.reverse:
                parser.error("--reverse requires a specific patch.")

            return applyAll(
                repo,
                history,
                historyPath,
                dryRun=args.dry_run,
            )

        manifestPath = resolvePatchPath(repo, args.patch)

        if args.reverse:
            return (
                0
                if reversePatch(
                    repo,
                    manifestPath,
                    history,
                    historyPath,
                )
                else 1
            )

        return (
            0
            if applyPatch(
                repo,
                manifestPath,
                history,
                historyPath,
                dryRun=args.dry_run,
            )
            else 1
        )

    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        return 1


# ==================================================================================
if __name__ == "__main__":
    sys.exit(main())
