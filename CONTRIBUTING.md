# Contributing

A small reproducible firmware case is especially useful. Include the invariant, a minimal original example, the expected finding, a control where the behavior is safe, and assumptions about the target. Never attach customer code, scanner licenses or proprietary manuals.

1. Discuss changes to fields or severity definitions in an issue.
2. Add a failing regression first. Use temporary directories and synthetic inputs.
3. Run `python -m unittest discover -s tests -v` with Python 3.11+ and Git.
4. Update both READMEs for changes to usage. If report rendering changes, regenerate examples/firmware/REPORT.md using the quickstart.
5. Explain the change and remaining limitations in your pull request.

Submissions should be yours to share under Apache-2.0. Please distinguish a manually labelled example from a measured benchmark.
