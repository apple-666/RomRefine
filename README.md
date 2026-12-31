![RomRefine — Embedded firmware review](docs/assets/romrefine.svg)

[简体中文](README.zh-CN.md) · [Example report](examples/firmware/REPORT.md) · [Review matrix](skills/embedded-code-review/references/defect-patterns.md) · [Release notes](CHANGELOG.md)

[![Check](https://github.com/apple-666/RomRefine/actions/workflows/check.yml/badge.svg)](https://github.com/apple-666/RomRefine/actions/workflows/check.yml)

**Can a disconnected sensor stall your main loop?** RomRefine helps an AI assistant trace that question from firmware requirements to a specific line of C or C++. Its offline Python companion checks that the reported source still matches what the reviewer saw.

Three portable skills cover project setup, firmware review and PC-lint Plus exception audits. The CLI uses only the Python standard library. It calls no model, sends no source code and does not run a scanner. Your chosen assistant handles the actual review under its own data policy.

## Try a review in one minute

Use Python 3.11+ in a UTF-8 terminal. The demo uses a **manually labelled** example. No API key, board or PC-lint license is needed.

```sh
git clone https://github.com/apple-666/RomRefine.git
cd RomRefine/examples/firmware
python demo.py > sample.json
python ../../tools/romrefine.py report sample.json
python ../../tools/romrefine.py lint-diff before.json after.json approvals.json
```

Expect one High finding at [sensor.c line 5](examples/firmware/src/sensor.c#L5) and one expected removal with two surviving control diagnostics. Edit the source after generating sample.json and repeat the report command. It should reject the stale snapshot. The [checked-in report](examples/firmware/REPORT.md) shows the original result.

## Review your project

Keep this checkout separate from the firmware. Point your assistant to the relevant SKILL.md and the absolute path of tools/romrefine.py. If your host discovers skills by folder, expose the three folders under skills individually and keep their references and templates. The CLI stays in this checkout.

| Start here | Example request |
|---|---|
| [Project setup](skills/cleancode-project-init/SKILL.md) | Prepare a module review for the sensor driver and its public header. Preserve existing rules. |
| [Embedded review](skills/embedded-code-review/SKILL.md) | Review tracked changes since HEAD~1. Trace interrupts and timeouts. Return the evidence bundle and identify unreviewed files. |
| [Deviation audit](skills/pclint-whitelist/SKILL.md) | Compare two normalized scans against approved file-level exceptions. Show lost controls and unexpected changes. |

```mermaid
flowchart LR
  A[Project config] --> B[Scope and source hashes]
  B --> C[AI or human review]
  C --> D[Evidence bundle]
  D --> E[Validated report]
  F[Scan logs and approvals] --> G[Diagnostic comparison]
```

Run commands from the firmware root. Replace TOOL with the path to the script. Git is required for incremental plans.

```sh
python TOOL init
python TOOL plan --base HEAD~1
# Have the reviewer create findings.json from that exact plan.
python TOOL report findings.json --base HEAD~1 --previous prior.json --fail-high > REVIEW.md
```

Omit --previous for a first run. Save reports in the firmware root for relative links. See the [field guide](docs/workflow.md) for JSON, exit codes, scope and history. The report verifies source anchors, not whether every defect was caught. A clean comparison is not a safety certification.

## What is tested

Run `python -m unittest discover -s tests -v` from this checkout. Tests exercise scope, Git changes, report validation, history and diagnostic comparisons. CI also reproduces the example report. The example is a regression fixture, not a measurement of model accuracy.

[Contribute a case](CONTRIBUTING.md) · [Security and private source](SECURITY.md) · [Apache-2.0](LICENSE)
