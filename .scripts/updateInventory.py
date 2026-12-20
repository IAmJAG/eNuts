import ast
import os

C_TARGET_DIR = "."
C_PROJECT_DIR = os.path.abspath(C_TARGET_DIR)
C_DOCS_DIR = os.path.join(C_PROJECT_DIR, ".docs")
C_OUTPUT_FILE = os.path.join(C_PROJECT_DIR, ".project", "inventory.md")

# --- Customization Controls ---

C_EXCLUDED_DIRECTORIES = {
    ".git",
    ".project",
    ".docs",
    ".idea",
    ".vscode",
    ".github",
    ".kilo",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".tox",
    "LOGS",
    "logs",
    "instructions",
    "node_modules",
    "venv",
    ".venv",
    "env",
    "dist",
    "build",
}

C_EXCLUDED_PATHS = {
    os.path.normpath(".test/results"),
}

C_EXCLUDED_EXTENSIONS = {
    ".tmp",
    ".cache",
    ".pyc",
    ".pyo",
    ".log",
}

C_EXCLUDED_FILES = {
    ".DS_Store",
    "Thumbs.db",
    ".gitignore",
}

C_EXCLUDED_VARIABLES = {
    "__all__",
}

# ------------------------------


def _getRelativePath(filePath):
    """Returns a normalized path relative to the project root."""
    return os.path.normpath(os.path.relpath(filePath, C_PROJECT_DIR))


def _isExcludedPath(filePath):
    """Checks whether a path belongs to an excluded directory or subtree."""
    lRelativePath = _getRelativePath(filePath)
    lPathParts = lRelativePath.split(os.sep)

    for lPart in lPathParts[:-1]:
        if lPart in C_EXCLUDED_DIRECTORIES:
            return True

    for lExcludedPath in C_EXCLUDED_PATHS:
        if lRelativePath == lExcludedPath or lRelativePath.startswith(
            lExcludedPath + os.sep
        ):
            return True

    return False


def _shouldIncludeFile(filePath):
    """Checks whether a file is allowed in the inventory."""
    if _isExcludedPath(filePath):
        return False

    lBaseName = os.path.basename(filePath)

    if lBaseName in C_EXCLUDED_FILES:
        return False

    _, lExtension = os.path.splitext(lBaseName)

    if lExtension.lower() in C_EXCLUDED_EXTENSIONS:
        return False

    return True


def _findDocPath(filePath):
    """Finds an optional matching source document under .docs/."""
    lRelativePath = _getRelativePath(filePath)
    lPathParts = lRelativePath.split(os.sep)

    if lPathParts[0] == "src":
        lPathParts = lPathParts[1:]

    if not lPathParts:
        return ""

    lFileName = lPathParts[-1]
    lFileStem, _ = os.path.splitext(lFileName)

    if lFileStem.startswith("__"):
        lFileStem = lFileStem[2:]
    elif lFileStem.startswith("_"):
        lFileStem = lFileStem[1:]

    lPathParts[-1] = f"{lFileStem}.md"

    lCandidatePath = os.path.join(
        C_DOCS_DIR,
        *lPathParts,
    )

    if os.path.isfile(lCandidatePath):
        return os.path.relpath(
            lCandidatePath,
            C_PROJECT_DIR,
        ).replace("\\", "/")

    return ""


def _classifyVariable(variableName, components):
    """Classifies a module-level variable as a constant or global."""
    if variableName in C_EXCLUDED_VARIABLES:
        return

    # Check G_ before the generic uppercase condition.
    if variableName.startswith("G_"):
        components["globals"].append(variableName)

    elif variableName.startswith("C_") or variableName.isupper():
        components["constants"].append(variableName)

    else:
        components["globals"].append(variableName)


def _parsePythonFile(filePath):
    """Extracts top-level classes, functions, constants, and globals."""
    lComponents = {
        "classes": [],
        "functions": [],
        "constants": [],
        "globals": [],
    }

    with open(filePath, "r", encoding="utf-8-sig") as lFile:
        tree = ast.parse(
            lFile.read(),
            filename=filePath,
        )

    for lNode in tree.body:
        if isinstance(lNode, ast.ClassDef):
            lComponents["classes"].append(lNode.name)

        elif isinstance(
            lNode,
            (ast.FunctionDef, ast.AsyncFunctionDef),
        ):
            lComponents["functions"].append(lNode.name)

        elif isinstance(lNode, ast.Assign):
            for lTarget in lNode.targets:
                if isinstance(lTarget, ast.Name):
                    _classifyVariable(
                        lTarget.id,
                        lComponents,
                    )

        elif isinstance(lNode, ast.AnnAssign):  # noqa: SIM102
            if isinstance(lNode.target, ast.Name):
                _classifyVariable(
                    lNode.target.id,
                    lComponents,
                )

    return lComponents


def _buildTreeLines(startDir, prefix=""):
    """Builds a directory tree containing only included files."""
    lTreeLines = []
    lEntries = []

    try:
        lNames = sorted(os.listdir(startDir))
    except OSError as lError:
        raise RuntimeError(f"Unable to inspect directory: {startDir}") from lError

    for lName in lNames:
        lFullPath = os.path.join(startDir, lName)

        if os.path.islink(lFullPath):
            continue

        if os.path.isdir(lFullPath):
            if lName in C_EXCLUDED_DIRECTORIES:
                continue

            if _isExcludedPath(lFullPath):
                continue

            lChildren = _buildTreeLines(lFullPath)

            if lChildren:
                lEntries.append((lName, True, lChildren))

        elif _shouldIncludeFile(lFullPath):
            lEntries.append((lName, False, []))

    for lIndex, (lName, lIsDirectory, lChildren) in enumerate(lEntries):
        lIsLast = lIndex == len(lEntries) - 1
        lConnector = "└── " if lIsLast else "├── "

        if lIsDirectory:
            lTreeLines.append(f"{prefix}{lConnector}{lName}/")

            lExtension = "    " if lIsLast else "│   "

            for lChildLine in lChildren:
                lTreeLines.append(f"{prefix}{lExtension}{lChildLine}")

        else:
            lTreeLines.append(f"{prefix}{lConnector}{lName}")

    return lTreeLines


def _buildFileDetailsLines():
    """Builds Python file details and declaration references."""
    lDetailLines = []
    lParseErrors = []

    for lRoot, lDirs, lFiles in os.walk(C_PROJECT_DIR):
        lDirs[:] = sorted(
            [
                lDir
                for lDir in lDirs
                if (
                    lDir not in C_EXCLUDED_DIRECTORIES
                    and not _isExcludedPath(os.path.join(lRoot, lDir))
                    and not os.path.islink(os.path.join(lRoot, lDir))
                )
            ]
        )

        lFilteredFiles = sorted(
            [
                lFile
                for lFile in lFiles
                if (
                    lFile.endswith(".py")
                    and _shouldIncludeFile(os.path.join(lRoot, lFile))
                )
            ]
        )

        if not lFilteredFiles:
            continue

        lRelativeRoot = os.path.relpath(
            lRoot,
            C_PROJECT_DIR,
        )

        lDirectoryPath = (
            "." if lRelativeRoot == "." else lRelativeRoot.replace(os.sep, "/")
        )

        lDetailLines.append(f"{lDirectoryPath}:")

        for lFile in lFilteredFiles:
            lFullPath = os.path.join(lRoot, lFile)
            lRelativeFile = _getRelativePath(lFullPath).replace("\\", "/")

            try:
                lComponents = _parsePythonFile(lFullPath)

            except (SyntaxError, UnicodeError, OSError) as lError:
                lParseErrors.append(f"{lRelativeFile}: {lError}")
                continue

            lDocPath = _findDocPath(lFullPath)

            lDetailLines.append(f"\t{lFile}")

            if lDocPath:
                lDetailLines.append(f"\t\tDocumentation: {lDocPath}")

            if lComponents["classes"]:
                lDetailLines.append("\t\tCLASSE(S):")

                for lClass in lComponents["classes"]:
                    lDetailLines.append(f"\t\t\t{lClass} -> {lRelativeFile}")

            if lComponents["functions"]:
                lDetailLines.append("\t\tFUNCTION(S):")

                for lFunction in lComponents["functions"]:
                    lDetailLines.append(f"\t\t\t{lFunction} -> {lRelativeFile}")

            if lComponents["constants"] or lComponents["globals"]:
                lDetailLines.append("\t\tCONSTANTS(S)/GLOBAL(S):")

                for lConstant in lComponents["constants"]:
                    lDetailLines.append(f"\t\t\t{lConstant} -> {lRelativeFile}")

                for lGlobal in lComponents["globals"]:
                    lDetailLines.append(f"\t\t\t{lGlobal} -> {lRelativeFile}")

        lDetailLines.append("")

    if lParseErrors:
        lErrorReport = "\n".join(f"  - {lError}" for lError in lParseErrors)

        raise RuntimeError(
            "Inventory generation stopped because some Python "
            "files could not be inspected:\n"
            f"{lErrorReport}"
        )

    return lDetailLines


def generateInventory():
    """Generates the project source and asset inventory."""
    os.makedirs(
        os.path.dirname(C_OUTPUT_FILE),
        exist_ok=True,
    )

    lLines = [
        "# eNuts Source & Asset Inventory",
        "",
        "## Current Directory Structure",
        "",
        "```text",
        "eNuts/",
    ]

    lLines.extend(_buildTreeLines(C_PROJECT_DIR))

    lLines.extend(
        [
            "```",
            "",
            "---",
            "",
            "## Python File Details & Code Components",
            "",
            "```text",
        ]
    )

    lLines.extend(_buildFileDetailsLines())

    lLines.extend(
        [
            "```",
            "",
        ]
    )

    with open(
        C_OUTPUT_FILE,
        "w",
        encoding="utf-8",
    ) as lFileHandle:
        lFileHandle.write("\n".join(lLines))

    print(f"Successfully generated {C_OUTPUT_FILE}")


if __name__ == "__main__":
    generateInventory()
