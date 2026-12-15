# ==================================================================================
import re
import sys
from pathlib import Path

# ==================================================================================
HUNK_PATTERN = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@(.*)$")


# ==================================================================================
def fixPatch(path: Path) -> Path:
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)

    output: list[str] = []
    index = 0
    fixed = 0

    while index < len(lines):
        line = lines[index]
        match = HUNK_PATTERN.match(line.rstrip("\r\n"))

        if match is None:
            output.append(line)
            index += 1
            continue

        oldStart, newStart, suffix = match.groups()

        oldCount = 0
        newCount = 0

        # Read hunk contents until the next hunk or file header.
        end = index + 1

        while end < len(lines):
            current = lines[end]

            if current.startswith("@@ "):
                break

            if (
                current.startswith("--- ")
                and end + 1 < len(lines)
                and lines[end + 1].startswith("+++ ")
            ):
                break

            if current.startswith("diff --git "):
                break

            if current.startswith(" "):
                oldCount += 1
                newCount += 1
            elif current.startswith("-"):
                oldCount += 1
            elif current.startswith("+"):
                newCount += 1
            elif current.startswith("\\"):
                pass
            else:
                break

            end += 1

        newline = "\r\n" if line.endswith("\r\n") else "\n"

        output.append(
            f"@@ -{oldStart},{oldCount} +{newStart},{newCount} @@{suffix}{newline}"
        )

        output.extend(lines[index + 1 : end])

        fixed += 1
        index = end

    fixedPath = path.with_name(f"{path.stem}.fixed{path.suffix}")
    fixedPath.write_text("".join(output), encoding="utf-8", newline="")

    print(f"[INFO] Processed {fixed} hunk(s).")
    print(f"[INFO] Fixed patch: {fixedPath}")

    return fixedPath


# ==================================================================================
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: py .scripts\\fix_patch.py <patch-file>")
        sys.exit(1)

    fixPatch(Path(sys.argv[1]))
