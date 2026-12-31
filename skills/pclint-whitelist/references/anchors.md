# Freeze the scan identity

Record the revision and dirty state, scanner version, working directory, compiler model, defines, include search order, loaded options, file list and translation-unit count. Keep original logs private and preserve duplicate diagnostics.

For each observation identify the emitting file and line, symbol, rule number, rendered message and relevant build branch. Inspect macro expansion and headers before deciding where the diagnostic belongs. Reconcile path aliases with the repository. Reject ambiguous basenames. Do not group different target variants together.

Normalize each scan as a UTF-8 JSON array. Each entry contains exactly file (project-relative, forward slashes), message (positive integer), line (positive integer) and text (nonempty diagnostic string). Keep message text identical across runs. For non-localizable diagnostics use a separate manual audit.
