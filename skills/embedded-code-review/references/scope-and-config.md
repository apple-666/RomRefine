# Scope and change impact

Read romrefine.json and inspect the plan's files, rules, excluded, removed_in_repo and sha256. Supported suffixes are .c .h .cc .cpp .cxx .hh .hpp. Full discovery skips .git and .romrefine. Nested vendor, generated and build folders may remain. Identify active translation units independently.

For incremental work use `python TOOL plan --base REV` at the Git root. REV is the exact base commit or its ref. For a pull request compute a merge base first. The comparison includes staged and unstaged tracked changes. Untracked additions are absent. A rename appears as deletion and addition. Repair stale module paths explicitly.

Read callers, users of changed headers, startup code and hardware definitions for context. If the actual defect is outside the selection, record a follow-up and request a wider plan before adding it as a finding. A config change alone requires a new full review.
