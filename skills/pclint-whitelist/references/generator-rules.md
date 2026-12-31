# Draft isolated PC-lint Plus options

Use the [Vector option reference](https://help.vector.com/pclintplus/Options.html) for the installed version. The supplied templates contain inactive comments. Render a candidate separately in a temporary review directory. Keep the project's standard option files intact.

1. Bind a positive decimal message number and the exact scanner-reported absolute path to one approved project file. Refuse ambiguous paths, wildcards, whitespace, quotes, parentheses, commas, backticks or control characters. Do not copy raw log lines into options.
2. Use the explicit full-path marker + in -efile. For example, the option -efile(714,+/demo/src/core.c) targets that file for diagnostic 714. Verify the actual platform spelling and available options before use.
3. Deduplicate by file and number. Write one option per line to a distinct candidate module file. List module option files by names that resolve from the scan's working directory. Load the candidate after baseline options and before translation units.
4. Preview the complete delta and match each option to its scope, owner and expiry. Never apply a global disable or a basename wildcard. Test with a separate working copy. The CLI compares logs only.
