#!/usr/bin/env python3

import argparse
import ast
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# ==================================================================================
C_PATCH_DIR = ".patches"
C_HISTORY_FILE = "applied.json"
C_BACKUP_DIR = ".backups"
C_RECORD_DIR = "records"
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
def gitValue(repo: Path, *args: str) -> str | None:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        return None

    return result.stdout.strip() or None


# ==================================================================================
def gitMetadata(repo: Path) -> dict:
    return {
        "root": str(repo),
        "remote": gitValue(repo, "remote", "get-url", "origin"),
        "branch": gitValue(repo, "branch", "--show-current"),
        "head": gitValue(repo, "rev-parse", "HEAD"),
    }


# ==================================================================================
def sha256File(path: Path) -> str | None:
    if not path.is_file():
        return None

    sha = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            sha.update(chunk)

    return sha.hexdigest()


# ==================================================================================
def getPatchRecordPath(repo: Path, patchHash: str) -> Path:
    return repo / C_PATCH_DIR / C_RECORD_DIR / f"{patchHash}.json"


# ==================================================================================
def loadPatchRecord(repo: Path, patchHash: str) -> dict | None:
    recordPath = getPatchRecordPath(repo, patchHash)

    if not recordPath.is_file():
        return None

    return loadJson(recordPath)


# ==================================================================================
def savePatchRecord(repo: Path, patchHash: str, record: dict) -> Path:
    recordPath = getPatchRecordPath(repo, patchHash)
    saveJson(recordPath, record)

    return recordPath


# ==================================================================================
def getCommitPaths(repo: Path, commit: str) -> set[str]:
    result = subprocess.run(
        ["git", "show", "--pretty=format:", "--name-only", commit],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Unable to inspect commit {commit}: {result.stderr.strip()}"
        )

    return {
        line.strip().replace("\\", "/")
        for line in result.stdout.splitlines()
        if line.strip()
    }


# ==================================================================================
def createPatchRecord(
    repo: Path,
    manifest: dict,
    manifestPath: Path,
    patchPath: Path,
    patchHash: str,
    backupPath: Path,
    createdFiles: list[str],
    beforeHashes: dict[str, str | None],
    afterHashes: dict[str, str | None],
) -> dict:
    now = timestamp()
    repository = gitMetadata(repo)
    recordPath = getPatchRecordPath(repo, patchHash)
    existing = loadPatchRecord(repo, patchHash)

    fileRecords = {}

    for target, afterHash in afterHashes.items():
        fileRecords[target] = {
            "before_sha256": beforeHashes.get(target),
            "after_sha256": afterHash,
            "created": target in createdFiles,
        }

    if existing:
        existing.setdefault("history", []).append(
            {
                "action": "reapplied",
                "timestamp": now,
                "commit": repository["head"],
            }
        )
        existing["status"] = "applied"
        existing["applied_at"] = now
        existing["reversed_at"] = None
        existing["repository"]["last_applied_head"] = repository["head"]
        existing.setdefault("commit_refs", []).append(
            {
                "action": "reapplied",
                "commit": repository["head"],
                "timestamp": now,
            }
        )
        existing["files"] = fileRecords
        existing["backup"] = backupPath.relative_to(repo).as_posix()
        existing["created_files"] = createdFiles
        record = existing
    else:
        record = {
            "name": manifest.get("name", manifestPath.parent.name),
            "phase": manifest.get("phase", manifestPath.parent.name),
            "version": manifest.get("version"),
            "sha256": patchHash,
            "status": "applied",
            "manifest": manifestPath.relative_to(repo).as_posix(),
            "patch_data": patchPath.relative_to(repo).as_posix(),
            "repository": {
                **repository,
                "base_commit": repository["head"],
                "last_applied_head": repository["head"],
            },
            "commit_refs": [
                {
                    "action": "applied",
                    "commit": repository["head"],
                    "timestamp": now,
                }
            ],
            "patch_commit": None,
            "applied_at": now,
            "reversed_at": None,
            "backup": backupPath.relative_to(repo).as_posix(),
            "created_files": createdFiles,
            "targets": list(afterHashes),
            "files": fileRecords,
            "history": [
                {
                    "action": "applied",
                    "timestamp": now,
                    "commit": repository["head"],
                }
            ],
        }

    saveJson(recordPath, record)

    return record


# ==================================================================================
def linkPatchCommit(repo: Path, patchHash: str) -> bool:
    record = loadPatchRecord(repo, patchHash)

    if not record:
        raise ValueError("Persistent patch record was not found.")

    commit = gitValue(repo, "rev-parse", "HEAD")

    if not commit:
        raise RuntimeError("Unable to resolve the current Git commit.")

    targetPaths = set(record["targets"])
    commitPaths = getCommitPaths(repo, commit)

    if not commitPaths or not commitPaths.issubset(targetPaths):
        raise ValueError(
            "HEAD must be a commit containing only files managed by this patch."
        )

    record["patch_commit"] = commit
    record.setdefault("commit_refs", []).append(
        {
            "action": "patch_commit",
            "commit": commit,
            "timestamp": timestamp(),
        }
    )
    record.setdefault("history", []).append(
        {
            "action": "commit_linked",
            "timestamp": timestamp(),
            "commit": commit,
        }
    )

    savePatchRecord(repo, patchHash, record)

    print(f"[SUCCESS] Linked patch commit: {commit}")

    return True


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

    if not all(isinstance(target, str) and target for target in targets):
        raise ValueError("Every target must be a non-empty string.")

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
        return False

    targets = list(files.keys())
    relativeTargets = [target.relative_to(repo).as_posix() for target in targets]
    backupPath = repo / C_PATCH_DIR / C_BACKUP_DIR / patchHash

    print(f"[INFO] Patch: {patchName}")
    print(f"[INFO] Phase: {phase}")

    for target in targets:
        print(f"[FILE] {target.relative_to(repo)}")

    if dryRun:
        print("[DRY RUN] No files were modified.")
        return True

    beforeHashes = {
        relativePath: sha256File(repo / relativePath)
        for relativePath in relativeTargets
    }

    baseCommit = gitValue(repo, "rev-parse", "HEAD")
    createdFiles = backupFiles(repo, backupPath, targets)

    try:
        writeFiles(files)

        afterHashes = {
            relativePath: sha256File(repo / relativePath)
            for relativePath in relativeTargets
        }

        persistentRecord = createPatchRecord(
            repo,
            manifest,
            manifestPath,
            patchPath,
            patchHash,
            backupPath,
            createdFiles,
            beforeHashes,
            afterHashes,
        )

    except Exception:
        restoreFiles(
            repo,
            backupPath,
            relativeTargets,
            createdFiles,
        )
        raise

    now = timestamp()
    repository = gitMetadata(repo)
    recordPath = getPatchRecordPath(repo, patchHash)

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
        "targets": relativeTargets,
        "base_commit": baseCommit,
        "applied_head": repository["head"],
        "record": recordPath.relative_to(repo).as_posix(),
        "patch_commit": persistentRecord.get("patch_commit"),
    }

    history["events"].append(
        {
            "name": patchName,
            "phase": phase,
            "sha256": patchHash,
            "action": "applied",
            "timestamp": now,
            "commit": baseCommit,
        }
    )

    saveJson(historyPath, history)

    print(f"[RECORD] {recordPath.relative_to(repo)}")
    print(f"[COMMIT] Base: {baseCommit or 'unavailable'}")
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

    persistentRecord = loadPatchRecord(repo, patchHash)
    patchCommit = persistentRecord.get("patch_commit") if persistentRecord else None

    if patchCommit:
        targetArguments = [target for target in record["targets"]]
        dirtyFiles = gitValue(
            repo,
            "status",
            "--porcelain",
            "--",
            *targetArguments,
        )

        if dirtyFiles:
            raise RuntimeError(
                "Cannot revert the patch because one or more target files "
                "have uncommitted changes."
            )

        result = subprocess.run(
            ["git", "revert", "--no-edit", patchCommit],
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            raise RuntimeError(
                "Git revert failed. Resolve the conflict or abort the revert. "
                f"{result.stderr.strip()}"
            )

        reversalMethod = "git_revert"
    else:
        backupPath = repo / record["backup"]

        if persistentRecord:
            for target, fileRecord in persistentRecord.get("files", {}).items():
                currentHash = sha256File(repo / target)

                if currentHash != fileRecord.get("after_sha256"):
                    raise RuntimeError(
                        f"Target changed since patch application; refusing to "
                        f"overwrite it: {target}"
                    )

        restoreFiles(
            repo,
            backupPath,
            record["targets"],
            record["created_files"],
        )

        reversalMethod = "backup_restore"

    now = timestamp()
    currentCommit = gitValue(repo, "rev-parse", "HEAD")

    record["status"] = "reversed"
    record["reversed_at"] = now
    record["reversal_method"] = reversalMethod
    record["reversed_at_commit"] = currentCommit

    if persistentRecord:
        persistentRecord["status"] = "reversed"
        persistentRecord["reversed_at"] = now
        persistentRecord["reversal_method"] = reversalMethod
        persistentRecord.setdefault("commit_refs", []).append(
            {
                "action": "reversed",
                "commit": currentCommit,
                "timestamp": now,
            }
        )
        persistentRecord.setdefault("history", []).append(
            {
                "action": "reversed",
                "timestamp": now,
                "commit": currentCommit,
                "method": reversalMethod,
            }
        )
        savePatchRecord(
            repo,
            patchHash,
            persistentRecord,
        )

    history["events"].append(
        {
            "name": record["name"],
            "phase": record["phase"],
            "sha256": patchHash,
            "action": "reversed",
            "timestamp": now,
            "commit": currentCommit,
            "method": reversalMethod,
        }
    )

    saveJson(historyPath, history)

    print(f"[SUCCESS] Reversed: {record['name']}/{record['phase']}")
    print(f"[INFO] Method: {reversalMethod}")
    print(f"[COMMIT] Reversal: {currentCommit or 'unavailable'}")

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
def showHistory(repo: Path, history: dict) -> None:
    if not history["patches"]:
        print("[INFO] No patch history found.")
        return

    for patchHash, record in history["patches"].items():
        print(f"[{record['status'].upper()}] {record['name']}/{record['phase']}")
        print(f"    SHA256: {record['sha256']}")
        print(f"    Applied: {record.get('applied_at')}")
        print(f"    Reversed: {record.get('reversed_at')}")
        print(f"    Base commit: {record.get('base_commit', 'unknown')}")
        print(f"    Applied HEAD: {record.get('applied_head', 'unknown')}")

        persistentRecord = loadPatchRecord(repo, patchHash)

        if persistentRecord:
            print(
                f"    Record: {getPatchRecordPath(repo, patchHash).relative_to(repo)}"
            )
            print(f"    Patch commit: {persistentRecord.get('patch_commit')}")
            print(
                "    Reversal commit: "
                f"{record.get('reversed_at_commit', 'not reversed')}"
            )

        print()


# ==================================================================================
def splitClasses(repo: Path, sourceFile: Path) -> int:
    """Split each top-level class in sourceFile into its own module.

    One file per class, using dunder + lowercase module names
    (e.g. ``__gameobjectpolicy.py`` for ``GameObjectPolicy``).  Each
    emitted module carries the module header, ``from __future__ import
    annotations``, the top-level imports from the source file, and the
    class definition.
    """
    source = sourceFile.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(sourceFile))

    directory = sourceFile.parent

    # Collect top-level import statements so every split module is
    # self-contained.
    imports: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            segment = ast.get_source_segment(source, node)
            if segment is not None:
                imports.append(segment)

    classes = [
        node for node in tree.body if isinstance(node, ast.ClassDef)
    ]

    if not classes:
        print(f"[INFO] No top-level classes found in {sourceFile}")
        return 0

    print(f"[INFO] Splitting {len(classes)} class(es) from {sourceFile.name}")

    for node in classes:
        className = node.name
        moduleName = f"__{className.lower()}.py"
        modulePath = directory / moduleName

        classSource = ast.get_source_segment(source, node)
        if classSource is None:
            print(f"[WARN] Could not extract source for {className}; skipping.")
            continue

        lines: list[str] = []
        lines.append("# ==================================================================================")
        lines.append("from __future__ import annotations")
        lines.append("")
        for imp in imports:
            lines.append(imp)
        if imports:
            lines.append("")
        lines.append("# ==================================================================================")
        lines.append("")
        lines.append(classSource)

        modulePath.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(f"[FILE] {modulePath.relative_to(repo)}")

    return 0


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

    parser.add_argument(
        "--link-commit",
        action="store_true",
        help=(
            "Link the current HEAD commit to an applied patch. "
            "The commit must modify only that patch's target files."
        ),
    )

    parser.add_argument(
        "--split-classes",
        action="store_true",
        help=(
            "Split each top-level class in a source file into its own module. "
            "One file per class, using dunder + lowercase module names. "
            "The patch argument must be the source Python file to split."
        ),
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
            showHistory(repo, history)
            return 0

        if args.patch is None:
            if args.reverse:
                parser.error("--reverse requires a specific patch.")

            if args.link_commit:
                parser.error("--link-commit requires a specific patch.")

            if args.split_classes:
                parser.error("--split-classes requires a specific patch.")

            return applyAll(
                repo,
                history,
                historyPath,
                dryRun=args.dry_run,
            )

        manifestPath = resolvePatchPath(repo, args.patch)

        if args.split_classes:
            if args.reverse:
                parser.error("--split-classes cannot be combined with --reverse.")
            if args.link_commit:
                parser.error("--split-classes cannot be combined with --link-commit.")

            return splitClasses(repo, args.patch)

        if args.link_commit and args.reverse:
            parser.error("--link-commit cannot be combined with --reverse.")

        if args.link_commit:
            manifest, _, patchPath = loadPatch(manifestPath, repo)
            patchHash = fileHash(manifestPath, patchPath)

            return 0 if linkPatchCommit(repo, patchHash) else 1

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

        applyPatch(
            repo,
            manifestPath,
            history,
            historyPath,
            dryRun=args.dry_run,
        )

        return 0

    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        return 1


# ==================================================================================
if __name__ == "__main__":
    sys.exit(main())
