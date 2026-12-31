# Compare and roll back

Use a single build variant. Confirm both scans succeeded, parsed the same number of units, used the same input set and differ only by the candidate. Inspect option loading failures even when the diagnostic count drops.

The approval input is an array. Each record has exactly file, message, scope set to file, owner, reason and until as an ISO calendar date. Every pair must be present in the baseline. Keep at least one unapproved same-number diagnostic in another file and one other number in the same file as controls for each approval.

The comparator removes all approved file/number pairs from the baseline multiset and compares the remainder to the candidate. Duplicates count. Exit 1 indicates missing or unexpected entries. Exit 2 indicates unusable evidence, including an empty scan or absent control. Neither is a pass.

On discrepancy unload the candidate, repeat the baseline and inspect the difference. For a pass retain the normalized evidence, original logs, decision record and next review date. Never treat a simulated pass as scanner certification.
