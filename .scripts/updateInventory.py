import ast
import os

C_TARGET_DIR = "."
C_PROJECT_DIR = os.path.abspath(C_TARGET_DIR)
C_DOCS_DIR = os.path.join(C_PROJECT_DIR, ".docs")
C_OUTPUT_FILE = os.path.join(C_PROJECT_DIR, ".project", "kb", "inventory.md")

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


def _validateProjectRoot():
    """Validates that the selected target is an eNuts project root."""
    requiredPaths = {
        ".project": os.path.isdir(os.path.join(C_PROJECT_DIR, ".project")),
        ".project/kb/inventory.md": os.path.isfile(
            os.path.join(C_PROJECT_DIR, ".project", "kb", "inventory.md")
        ),
        ".scripts": os.path.isdir(os.path.join(C_PROJECT_DIR, ".scripts")),
        "src": os.path.isdir(os.path.join(C_PROJECT_DIR, "src")),
    }

    missingPaths = [path for path, exists in requiredPaths.items() if not exists]

    if missingPaths:
        missingReport = "\n".join(f"  - {path}" for path in missingPaths)

        raise RuntimeError(
            "The selected target is not a valid eNuts project root.\n"
            f"Missing required paths:\n{missingReport}"
        )


def _getRelativePath(filePath):
    """Returns a normalized path relative to the project root."""
    return os.path.normpath(os.path.relpath(filePath, C_PROJECT_DIR))


def _isExcludedPath(filePath):
    """Checks whether a path belongs to an excluded directory or subtree."""
    relativePath = _getRelativePath(filePath)
    pathParts = relativePath.split(os.sep)

    for pathPart in pathParts[:-1]:
        if pathPart in C_EXCLUDED_DIRECTORIES:
            return True

    for excludedPath in C_EXCLUDED_PATHS:
        if relativePath == excludedPath or relativePath.startswith(
            excludedPath + os.sep
        ):
            return True

    return False


def _shouldIncludeFile(filePath):
    """Checks whether a file is allowed in the inventory."""
    if os.path.islink(filePath):
        return False

    if _isExcludedPath(filePath):
        return False

    baseName = os.path.basename(filePath)

    if baseName in C_EXCLUDED_FILES:
        return False

    _, extension = os.path.splitext(baseName)

    if extension.lower() in C_EXCLUDED_EXTENSIONS:
        return False

    return True


def _findDocPath(filePath):
    """Finds an optional matching source document under .docs/."""
    relativePath = _getRelativePath(filePath)
    pathParts = relativePath.split(os.sep)

    if pathParts[0] == "src":
        pathParts = pathParts[1:]

    if not pathParts:
        return ""

    fileName = pathParts[-1]
    fileStem, _ = os.path.splitext(fileName)

    if fileStem.startswith("__"):
        fileStem = fileStem[2:]
    elif fileStem.startswith("_"):
        fileStem = fileStem[1:]

    pathParts[-1] = f"{fileStem}.md"

    candidatePath = os.path.join(
        C_DOCS_DIR,
        *pathParts,
    )

    if os.path.isfile(candidatePath):
        return os.path.relpath(
            candidatePath,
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
    with open(filePath, "r", encoding="utf-8-sig") as fileHandle:
        tree = ast.parse(
            fileHandle.read(),
            filename=filePath,
        )

    components = {
        "classes": [],
        "functions": [],
        "constants": [],
        "globals": [],
    }

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            components["classes"].append(node.name)

        elif isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef),
        ):
            components["functions"].append(node.name)

        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    _classifyVariable(
                        target.id,
                        components,
                    )

        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name):
                _classifyVariable(
                    node.target.id,
                    components,
                )

    return components


def _buildTreeLines(startDir, prefix=""):
    """Builds a directory tree containing only included files."""
    treeLines = []
    entries = []

    try:
        names = sorted(os.listdir(startDir))
    except OSError as error:
        raise RuntimeError(f"Unable to inspect directory: {startDir}") from error

    for name in names:
        fullPath = os.path.join(startDir, name)

        if os.path.islink(fullPath):
            continue

        if os.path.isdir(fullPath):
            if name in C_EXCLUDED_DIRECTORIES:
                continue

            if _isExcludedPath(fullPath):
                continue

            children = _buildTreeLines(fullPath)

            if children:
                entries.append((name, True, children))

        elif _shouldIncludeFile(fullPath):
            entries.append((name, False, []))

    for index, (name, isDirectory, children) in enumerate(entries):
        isLast = index == len(entries) - 1
        connector = "└── " if isLast else "├── "

        if isDirectory:
            treeLines.append(f"{prefix}{connector}{name}/")

            extension = "    " if isLast else "│   "

            for childLine in children:
                treeLines.append(f"{prefix}{extension}{childLine}")

        else:
            treeLines.append(f"{prefix}{connector}{name}")

    return treeLines


def _buildFileDetailsLines():
    """Builds Python file details and declaration references."""
    detailLines = []
    parseErrors = []

    for root, directories, files in os.walk(C_PROJECT_DIR):
        directories[:] = sorted(
            [
                directory
                for directory in directories
                if (
                    directory not in C_EXCLUDED_DIRECTORIES
                    and not _isExcludedPath(os.path.join(root, directory))
                    and not os.path.islink(os.path.join(root, directory))
                )
            ]
        )

        filteredFiles = sorted(
            [
                fileName
                for fileName in files
                if (
                    fileName.endswith(".py")
                    and _shouldIncludeFile(os.path.join(root, fileName))
                )
            ]
        )

        if not filteredFiles:
            continue

        relativeRoot = os.path.relpath(
            root,
            C_PROJECT_DIR,
        )

        directoryPath = (
            "." if relativeRoot == "." else relativeRoot.replace(os.sep, "/")
        )

        detailLines.append(f"{directoryPath}:")

        for fileName in filteredFiles:
            fullPath = os.path.join(root, fileName)
            relativeFile = _getRelativePath(fullPath).replace("\\", "/")

            try:
                components = _parsePythonFile(fullPath)

            except (SyntaxError, UnicodeError, OSError) as error:
                parseErrors.append(f"{relativeFile}: {error}")
                continue

            docPath = _findDocPath(fullPath)

            detailLines.append(f"\t{fileName}")

            if docPath:
                detailLines.append(f"\t\tDocumentation: {docPath}")

            if components["classes"]:
                detailLines.append("\t\tCLASSE(S):")

                for className in components["classes"]:
                    detailLines.append(f"\t\t\t{className} -> {relativeFile}")

            if components["functions"]:
                detailLines.append("\t\tFUNCTION(S):")

                for functionName in components["functions"]:
                    detailLines.append(f"\t\t\t{functionName} -> {relativeFile}")

            if components["constants"] or components["globals"]:
                detailLines.append("\t\tCONSTANTS(S)/GLOBAL(S):")

                for constantName in components["constants"]:
                    detailLines.append(f"\t\t\t{constantName} -> {relativeFile}")

                for globalName in components["globals"]:
                    detailLines.append(f"\t\t\t{globalName} -> {relativeFile}")

        detailLines.append("")

    if parseErrors:
        errorReport = "\n".join(f"  - {error}" for error in parseErrors)

        raise RuntimeError(
            "Inventory generation stopped because some Python "
            "files could not be inspected:\n"
            f"{errorReport}"
        )

    return detailLines


def generateInventory():
    """Generates the project source and asset inventory."""
    _validateProjectRoot()

    lines = [
        "# eNuts Source & Asset Inventory",
        "",
        "## Current Directory Structure",
        "",
        "```text",
        "eNuts/",
    ]

    lines.extend(_buildTreeLines(C_PROJECT_DIR))

    lines.extend(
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

    lines.extend(_buildFileDetailsLines())

    lines.extend(
        [
            "```",
            "",
        ]
    )

    os.makedirs(
        os.path.dirname(C_OUTPUT_FILE),
        exist_ok=True,
    )

    with open(
        C_OUTPUT_FILE,
        "w",
        encoding="utf-8",
    ) as fileHandle:
        fileHandle.write("\n".join(lines))

    print(f"Successfully generated {C_OUTPUT_FILE}")


if __name__ == "__main__":
    generateInventory()
