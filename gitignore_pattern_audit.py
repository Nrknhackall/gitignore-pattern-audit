"""Apply a practical subset of gitignore patterns to supplied paths."""
from __future__ import annotations

import argparse
import fnmatch
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Rule:
    pattern: str
    negate: bool
    anchored: bool
    has_slash: bool
    directory_only: bool


def parse_rules(text: str) -> tuple[list[Rule], list[str]]:
    rules: list[Rule] = []
    warnings: list[str] = []
    for number, raw in enumerate(text.splitlines(), 1):
        if not raw or raw.startswith("#"):
            continue
        pattern = raw
        if pattern.startswith("\\#") or pattern.startswith("\\!"):
            pattern = pattern[1:]
        negate = pattern.startswith("!")
        if negate:
            pattern = pattern[1:]
        if not pattern:
            warnings.append(f"line {number}: empty pattern")
            continue
        directory_only = pattern.endswith("/")
        pattern = pattern.rstrip("/")
        anchored = pattern.startswith("/")
        pattern = pattern.lstrip("/")
        if "\\" in pattern:
            warnings.append(f"line {number}: escaped spaces and backslash escapes are not supported")
            continue
        rules.append(Rule(pattern, negate, anchored, "/" in pattern, directory_only))
    return rules, warnings


def _matches(rule: Rule, path: str, is_dir: bool) -> bool:
    parts = path.split("/")
    candidates = ["/".join(parts[:index]) for index in range(1, len(parts) + 1)]
    if rule.directory_only:
        if not is_dir:
            candidates = candidates[:-1]
        return any(_pattern_matches(rule, candidate) for candidate in candidates)
    return _pattern_matches(rule, path) or (not rule.anchored and not rule.has_slash and any(fnmatch.fnmatchcase(part, rule.pattern) for part in parts))


def _pattern_matches(rule: Rule, path: str) -> bool:
    if rule.anchored or rule.has_slash:
        return fnmatch.fnmatchcase(path, rule.pattern)
    return any(fnmatch.fnmatchcase(part, rule.pattern) for part in path.split("/"))


def evaluate(text: str, paths: list[tuple[str, bool]]) -> tuple[list[tuple[str, bool, str | None]], list[str]]:
    rules, warnings = parse_rules(text)
    results = []
    for raw_path, is_dir in paths:
        path = raw_path.replace("\\", "/").strip("/")
        parts = path.split("/")
        ignored_parent = False
        parent_match = None
        ignored = False
        matched = None
        for index in range(1, len(parts) + 1):
            candidate = "/".join(parts[:index])
            candidate_is_dir = index < len(parts) or is_dir
            if ignored_parent:
                candidate_ignored, candidate_match = True, parent_match
            else:
                candidate_ignored, candidate_match = False, None
                for rule in rules:
                    if _matches(rule, candidate, candidate_is_dir):
                        candidate_ignored = not rule.negate
                        candidate_match = ("!" if rule.negate else "") + rule.pattern
            ignored, matched = candidate_ignored, candidate_match
            if candidate_is_dir and ignored:
                ignored_parent = True
                parent_match = matched
        results.append((raw_path, ignored, matched))
    return results, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Preview gitignore pattern decisions for paths (no files changed)")
    parser.add_argument("ignore_file", type=Path)
    parser.add_argument("paths", nargs="+", help="relative paths to evaluate")
    parser.add_argument("--dirs", nargs="*", default=[], help="paths that represent directories")
    args = parser.parse_args(argv)
    try:
        text = args.ignore_file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    dir_set = set(args.dirs)
    results, warnings = evaluate(text, [(path, path in dir_set) for path in args.paths])
    for warning in warnings:
        print(f"warning: {warning}")
    for path, ignored, rule in results:
        print(f"{'IGNORED' if ignored else 'TRACKED'}\t{path}\t{rule or '-'}")
    return 0 if not warnings else 1


if __name__ == "__main__":
    raise SystemExit(main())
