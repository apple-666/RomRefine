"""Offline review companion. Run from the firmware root with Python 3.11+."""

import argparse
import collections
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import quote

EXTENSIONS = {".c", ".h", ".cpp", ".hpp", ".cc", ".cxx", ".hh"}
LEVELS = ("High", "Medium", "Low")
CONFIG = Path("romrefine.json")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def string(value):
    return isinstance(value, str) and value.strip() and value.expandtabs().isprintable()


def file_path(name):
    require(
        string(name) and "\\" not in name and ":" not in name, f"invalid path: {name}"
    )
    path = Path(name)
    require(
        not path.is_absolute() and ".." not in path.parts and path.as_posix() == name,
        f"use a normalized project-relative path: {name}",
    )
    require(path.resolve().is_relative_to(Path.cwd()), f"path escapes project: {name}")
    return path


def source(name):
    path = file_path(name)
    require(
        path.is_file() and path.suffix.lower() in EXTENSIONS, f"invalid source: {name}"
    )
    return path


def git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE).stdout


def plan(base=None):
    cfg = read(CONFIG)
    require(
        isinstance(cfg, dict) and set(cfg) == {"mode", "files", "rules", "ignore"},
        "expected mode, files, rules and ignore",
    )
    mode = cfg["mode"]
    require(mode in ("full", "module"), "mode must be full or module")
    files = cfg["files"]
    require(
        isinstance(files, list)
        and all(string(x) for x in files)
        and len(set(files)) == len(files),
        "files must be unique paths",
    )
    require(
        isinstance(cfg["rules"], list) and all(string(x) for x in cfg["rules"]),
        "rules must be a list of nonempty strings",
    )
    require(isinstance(cfg["ignore"], list), "ignore must be a list")
    for item in cfg["ignore"]:
        require(
            isinstance(item, dict)
            and set(item) == {"file", "reason"}
            and string(item["reason"]),
            "each exclusion needs file and reason",
        )
        source(item["file"])
    if mode == "module":
        require(files, "module requires at least one file")
        inventory = {source(x).as_posix() for x in files}
    else:
        require(not files, "full requires an empty files list")
        inventory = {
            source(p.as_posix()).as_posix()
            for p in Path(".").rglob("*")
            if p.suffix.lower() in EXTENSIONS
            and p.is_file()
            and not {".git", ".romrefine"}.intersection(p.parts)
        }
    excluded = {x["file"] for x in cfg["ignore"]}
    require(
        len(excluded) == len(cfg["ignore"]) and excluded <= inventory,
        "duplicate or out-of-scope exclusion",
    )
    removed = []
    if base:
        require(
            not git("rev-parse", "--show-prefix").strip(), "run at the repository root"
        )
        rev = (
            git("rev-parse", "--verify", "--end-of-options", base + "^{commit}")
            .decode()
            .strip()
        )

        def changed(filter_by):
            data = git(
                "diff",
                "--no-renames",
                "--name-only",
                "-z",
                "--diff-filter=" + filter_by,
                rev,
                "--",
            )
            return {
                n
                for n in data.decode().split("\0")
                if PurePosixPath(n).suffix.lower() in EXTENSIONS
            }

        inventory &= changed("ACMT")
        removed = sorted(changed("D"))
        base = rev
    selected = sorted(inventory - excluded)
    return {
        "mode": mode,
        "base": base,
        "files": selected,
        "removed_in_repo": removed,
        "excluded": cfg["ignore"],
        "rules": cfg["rules"],
        "sha256": {
            x: hashlib.sha256(Path(x).read_bytes()).hexdigest() for x in selected
        },
    }


def findings(items, scope=None):
    require(isinstance(items, list), "findings must be an array")
    index = {}
    fields = {"id", "file", "line", "severity", "evidence", "impact", "fix"}
    for item in items:
        require(
            isinstance(item, dict) and set(item) == fields,
            f"expected fields {sorted(fields)}",
        )
        require(
            all(string(item[k]) for k in fields - {"line"}), "blank or multiline field"
        )
        key = item["id"]
        require(
            re.fullmatch(r"[A-Za-z0-9_-]+", key) and key not in index,
            f"invalid or duplicate id {key}",
        )
        require(item["severity"] in LEVELS, f"unknown severity: {key}")
        line = item["line"]
        require(type(line) is int and line > 0, f"invalid line: {key}")
        if scope is not None:
            name = item["file"]
            require(name in scope, f"outside review scope: {name}")
            lines = Path(name).read_text(encoding="utf-8").splitlines()
            require(
                line <= len(lines) and lines[line - 1].strip() == item["evidence"],
                f"stale line or evidence: {key}",
            )
        index[key] = item
    return index


def escape(text):
    return re.sub(r"([\\\x60*_\[\]<>|!~&])", r"\\\1", text)


def report(args):
    scope = plan(args.base)
    require(scope["files"], "no reviewable files")
    bundle = read(args.input)
    require(
        isinstance(bundle, dict)
        and set(bundle) == {"plan", "findings"}
        and bundle["plan"] == scope,
        "scope or source changed; refresh the plan",
    )
    current = findings(bundle["findings"], scope["files"])
    old = {}
    if args.previous:
        previous = read(args.previous)
        old = findings(previous["findings"])
    rows = [
        "# RomRefine",
        "",
        f"Scope: {scope['mode']} · {len(scope['files'])} files",
        "",
    ]
    for name in scope["files"]:
        rows.append(f"- [{escape(name)}]({quote(name)})")
    for item in scope["excluded"]:
        rows.append(f"- Excluded: {escape(item['file'])} — {escape(item['reason'])}")
    for name in scope["removed_in_repo"]:
        rows.append(f"- Removed in repository: {escape(name)}")
    for level in LEVELS:
        group = [x for x in current.values() if x["severity"] == level]
        rows.extend(["", f"## {level} ({len(group)})", ""])
        for item in sorted(group, key=lambda x: (x["file"], x["line"], x["id"])):
            key, name, line = item["id"], item["file"], item["line"]
            prior = old.get(key)
            require(
                not prior or prior["file"] == name, f"ID reused in another file: {key}"
            )
            state = "retained" if prior else ("new" if args.previous else "observed")
            if prior and prior["severity"] != level:
                state += f", formerly {prior['severity']}"
            rows.extend(
                [
                    f"### {escape(key)} ({state})",
                    "",
                    f"[{escape(name)}:{line}]({quote(name)}#L{line})",
                    "",
                    "    " + item["evidence"],
                    "",
                    f"- Impact: {escape(item['impact'])}",
                    f"- Fix: {escape(item['fix'])}",
                    "",
                ]
            )
    rows.extend(["## History", ""])
    if not args.previous:
        rows.append("No previous review supplied.")
    elif not old.keys() - current.keys():
        rows.append("All prior IDs accounted for.")
    for key in sorted(old.keys() - current.keys()):
        state = (
            "needs confirmation"
            if old[key]["file"] in scope["files"]
            else "not reviewed"
        )
        rows.append(f"- {escape(key)} · {escape(old[key]['file'])} · {state}")
    print("\n".join(rows))
    return int(
        args.fail_high and any(x["severity"] == "High" for x in current.values())
    )


def diagnostics(path):
    entries = read(path)
    require(
        isinstance(entries, list) and entries, "empty scan or invalid diagnostic list"
    )
    counts = collections.Counter()
    for row in entries:
        require(
            isinstance(row, dict)
            and set(row) == {"file", "message", "line", "text"}
            and string(row["file"])
            and string(row["text"])
            and all(type(row[k]) is int and row[k] > 0 for k in ("message", "line")),
            "malformed diagnostic",
        )
        path = source(row["file"])
        require(
            path.resolve().relative_to(Path.cwd()).as_posix() == row["file"],
            "use the canonical path for each diagnostic",
        )
        counts[row["file"], row["message"], row["line"], row["text"]] += 1
    return counts


def compare(args):
    before, after = diagnostics(args.before), diagnostics(args.after)
    records = read(args.records)
    require(isinstance(records, list) and records, "missing approvals")
    approved = set()
    for r in records:
        require(
            isinstance(r, dict)
            and set(r) == {"file", "message", "owner", "reason", "until", "scope"}
            and all(string(r[k]) for k in ("file", "owner", "reason", "until"))
            and r["scope"] == "file"
            and type(r["message"]) is int
            and r["message"] > 0,
            "expected explicit file-level approval",
        )
        require(
            datetime.date.fromisoformat(r["until"]) >= datetime.date.today(),
            "expired approval",
        )
        source(r["file"])
        pair = r["file"], r["message"]
        require(
            pair not in approved and any(x[:2] == pair for x in before),
            "duplicate or unmatched approval",
        )
        approved.add(pair)
    for name, number in approved:
        require(
            any(
                x[0] != name and x[1] == number and x[:2] not in approved
                for x in before
            )
            and any(
                x[0] == name and x[1] != number and x[:2] not in approved
                for x in before
            ),
            "missing same-number or same-file control",
        )
    expected = collections.Counter(
        {k: v for k, v in before.items() if k[:2] not in approved}
    )
    emit(
        {
            "expected_removals": (before - expected).total(),
            "missing": list((expected - after).elements()),
            "unexpected": list((after - expected).elements()),
        }
    )
    return int(expected != after)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    for name in ("plan", "report"):
        sub = commands.add_parser(name)
        sub.add_argument("--base", help="compare tracked worktree to this Git revision")
    sub.add_argument("input", type=Path)
    sub.add_argument("--previous", type=Path)
    sub.add_argument("--fail-high", action="store_true")
    lint = commands.add_parser("lint-diff")
    for arg in ("before", "after", "records"):
        lint.add_argument(arg, type=Path)
    args = parser.parse_args()
    if args.command == "init":
        with CONFIG.open("x", encoding="utf-8") as f:
            json.dump(
                {"mode": "full", "files": [], "rules": [], "ignore": []}, f, indent=2
            )
            f.write("\n")
    elif args.command == "plan":
        emit(plan(args.base))
    elif args.command == "report":
        return report(args)
    else:
        return compare(args)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"RomRefine: {error}", file=sys.stderr)
        sys.exit(2)
