---
name: cleancode-project-init
description: Set up RomRefine for an embedded C/C++ project. Use on first adoption, to choose a file set or to change review policy. 初始化嵌入式审查范围、规则和排除项。
---

# Establish a review contract

Run from the chosen firmware root. Locate tools/romrefine.py in the RomRefine checkout. Refer to its absolute path as TOOL. If the checkout is missing, ask for its location. Do not install anything silently.

1. Identify the board, active build variant, generated sources, ownership boundaries and intended review unit. Use build manifests as evidence. Mark unknowns. Do not infer build membership from directory names alone.
2. Read romrefine.json if present. For a new project run `python TOOL init`. Existing files are never reset. Present a minimal change for a scope change. Preserve unrelated rules.
3. Use [scope](templates/settings.md), [invariants](templates/rules.md) and [exclusions](templates/ignore.md) to populate the four JSON fields. Ask only about unresolved choices that change coverage. A whole-tree inventory can be large, so inspect the plan before committing to review it.
4. Run `python TOOL plan`. Check inventory against the build manifest, including paired headers. Report selected and excluded counts, missing context and the next review command. Stop on a configuration error or an empty selection. Do not claim that planning reviewed the code.

The configuration is a project file. Keep workstation paths, secrets and diagnostic dumps out of it.
