"""Archive and trim the Markdown filesystem, or append one work log entry."""

import argparse
import re
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOP_TASK = re.compile(r"^- \[[ xX]\] ")
CHECKBOX = re.compile(r"^\s*- \[([ xX])\] ")


def current_context(text: str) -> str:
    lines = text.splitlines()
    if lines.count("## Now") != 1:
        raise ValueError("CONTEXT.md needs exactly one ## Now section.")
    start = lines.index("## Now")
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[:end]).strip()


def open_tasks(text: str) -> str:
    output = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if line == "## Archive":
            index += 1
            while index < len(lines) and not lines[index].startswith("## "):
                index += 1
            continue
        if not TOP_TASK.match(line):
            output.append(line)
            index += 1
            continue
        start = index
        index += 1
        while index < len(lines) and (
            not lines[index].strip() or lines[index][0].isspace()
        ):
            index += 1
        task = lines[start:index]
        if any(match[1] == " " for entry in task if (match := CHECKBOX.match(entry))):
            output.extend(task)
    kept = []
    next_content = ""
    for line in reversed(output):
        if line.startswith("## ") and (
            not next_content or next_content.startswith("## ")
        ):
            continue
        kept.append(line)
        if line.strip():
            next_content = line
    return re.sub(r"\n{3,}", "\n\n", "\n".join(reversed(kept))).strip()


def trim_docs(root: Path) -> None:
    paths = [root / f"{name}.md" for name in ("CONTEXT", "TODO")]
    originals = [path.read_bytes() for path in paths]
    trimmed = [
        current_context(originals[0].decode("utf-8")),
        open_tasks(originals[1].decode("utf-8")),
    ]
    archive = root / "archive"
    archive.mkdir(exist_ok=True)
    stamp = datetime.now().astimezone().strftime("%Y%m%d-%H%M%S-%f")
    snapshots = [archive / f"{path.stem}-{stamp}.md" for path in paths]
    for snapshot, original in zip(snapshots, originals, strict=True):
        with snapshot.open("xb") as output:
            output.write(original)
        if snapshot.read_bytes() != original:
            raise OSError(f"Archive verification failed for {snapshot.name}.")

    if any(
        path.read_bytes() != blob for path, blob in zip(paths, originals, strict=True)
    ):
        raise OSError(
            "The live documents changed during the archive. Read them again before trimming."
        )
    for path, old, new, snapshot in zip(
        paths, originals, trimmed, snapshots, strict=True
    ):
        archive_path = snapshot.relative_to(root).as_posix()
        content = f"{new}\n\n## Archive\n\n- [Previous copy]({archive_path})\n"
        encoded = content.encode("utf-8")
        path.write_bytes(encoded)
        print(
            f"{path.name} {len(old.splitlines())} lines / {len(old)} bytes -> {len(encoded.splitlines())} lines / {len(encoded)} bytes. Saved {archive_path}."
        )


def append_log(root: Path, fields: dict[str, str]) -> None:
    head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    parts = [datetime.now().astimezone().isoformat(timespec="seconds")]
    for key, value in fields.items():
        if value:
            cleaned = " ".join(value.split()).replace("|", "/")
            parts.append(f"{key}={cleaned}")
    parts.append(f"base={head.stdout.strip() or 'none'}")
    with (root / "LOG.md").open("a", encoding="utf-8", newline="\n") as log:
        log.write(" | ".join(parts) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    commands = parser.add_subparsers(dest="command", required=True)
    trim = commands.add_parser(
        "trim", help="Archive current context and TODO, then trim them"
    )
    trim.add_argument(
        "--archive",
        action="store_true",
        required=True,
        help="Save both original files before trimming",
    )
    log = commands.add_parser("log", help="Append one project log record")
    log.add_argument("--agent", required=True)
    log.add_argument("--model", default="")
    log.add_argument(
        "--mode", choices=("present", "absent", "unknown"), default="unknown"
    )
    log.add_argument("--spec", required=True)
    log.add_argument("--did", required=True)
    log.add_argument("--files", default="")
    log.add_argument("--gate", required=True)
    args = parser.parse_args()
    try:
        if args.command == "trim":
            trim_docs(args.root)
        else:
            fields = vars(args).copy()
            del fields["root"], fields["command"]
            append_log(args.root, fields)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
