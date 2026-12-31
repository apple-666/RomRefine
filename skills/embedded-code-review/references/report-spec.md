# Evidence contract

Use UTF-8. Store a JSON object with exactly plan and findings. Paste the entire output of plan into the first field. The second is an array of objects with the following fields.

| Key | Meaning |
|---|---|
| id | Stable ASCII letters, digits, underscores or hyphens. Derive from component and invariant. |
| file | Exact plan path |
| line | One-based line number |
| severity | High, Medium or Low |
| evidence | Exact text of that source line with outer whitespace stripped |
| impact | Trigger, execution path and consequence |
| fix | Specific change and expected outcome |

Use an empty array only after reviewing all selected files. Do not include sensitive source lines in shared output. Run `python TOOL report findings.json --previous prior.json --fail-high` from the project root. Omit the previous option on first review. Repeat --base REV for incremental runs. Save Markdown at the firmware root so links resolve.

Exit 0 means accepted input, 1 indicates an active High gate, 2 means invalid or stale input. A report verifies file content and anchors, not reasoning or execution coverage. Retained IDs must belong to the same file. On renames document the mapping manually. Compare with the last relevant review, including items still awaiting confirmation.
