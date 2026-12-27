# Gitignore Pattern Audit

Preview ignore decisions for a supplied list of relative paths without touching files. Supports comments, negation with last matching rule precedence, basename globs, slash-containing and root-anchored patterns, and directory-only rules. Like Git, a negation cannot re-include a path beneath an ignored parent directory. Reports unsupported backslash escapes as warnings.

```powershell
python gitignore_pattern_audit.py .gitignore debug.log src/cache.bin --dirs build
```

Requires Python 3.10+ and the standard library only. Exit status is 0 with no unsupported patterns, 1 when warnings are reported, and 2 when the ignore file cannot be read. This is a practical subset, not a complete Git implementation.

Run tests with `python -m unittest discover -s tests -v`.
