# Field guide / 命令与字段

Run from the firmware root in UTF-8. TOOL stands for the absolute path to tools/romrefine.py. The CLI prints JSON or Markdown to stdout and sends errors to stderr. Keep output filenames separate from input files. Shell redirection can truncate an existing file even if validation fails.

请在固件根目录执行。TOOL 代表脚本绝对路径。标准输出为 JSON 或 Markdown，错误走标准错误流。输出到新文件，通过核验后再替换旧报告。

## Scope / 范围

`python TOOL init` creates romrefine.json exclusively. See the [module sample](../examples/firmware/romrefine.json). For full discovery use the following configuration.

```json
{"mode":"full","files":[],"rules":[],"ignore":[]}
```

- files uses normalized relative paths. full walks C/C++ source and header files except .git and .romrefine. module requires a nonempty unique list. The inventory is independent of the target build.
- rules holds review instructions. ignore holds objects with file and reason. It excludes whole files, independently from scanner approvals.
- `python TOOL plan --base REV` compares the worktree to REV at the repository root. It includes tracked staged and unstaged changes. A rename yields a removal and addition. Removed files are listed repository-wide. Update obsolete module paths first.
- Byte hashes change with line endings. Generate the plan and report on the same checkout. Regenerate after any relevant source or config edit.

full 按磁盘文件建清单，module 按 files 列表选择。rules 写检查要求，ignore 每条包含 file 和 reason。增量只取清单与 Git 已跟踪变化的交集。删除项来自整个仓库。重命名按删除和新增处理。切换换行符也会改变哈希。

## Findings / 证据包

Create findings.json with exactly two fields. Copy the JSON output of plan into plan unchanged. Populate findings with objects like the following. See the [working producer](../examples/firmware/demo.py).

```json
{
  "id": "SENSOR-01",
  "file": "src/sensor.c",
  "line": 5,
  "severity": "High",
  "evidence": "while ((*status & 1u) == 0u) {",
  "impact": "A missing READY flag can block the caller indefinitely.",
  "fix": "Return a timeout and let the caller recover."
}
```

Use stable IDs and exact trimmed lines. Severity is High, Medium or Low. A previous bundle enables comparison by ID. Absence within scope means needs confirmation. Absence outside scope means not reviewed. Preserve earlier bundles until the disposition is verified.

findings.json 顶层只有 plan 和 findings。前者是完整计划对象，后者是告警数组。行号从 1 开始，evidence 取去掉首尾空白的源码原行。ID 在行号变化时保持稳定。复查未出现的告警分为待确认和未复查，保留历史证据直至人工确认。

## Diagnostic comparison / 诊断对比

`python TOOL lint-diff before.json after.json approvals.json` compares normalized JSON arrays. Consult the [example inputs](../examples/firmware/before.json), [approval format](../examples/firmware/approvals.json) and [verification procedure](../skills/pclint-whitelist/references/verification.md). Normalize paths to existing project files. For each approved file and number, preserve an unapproved same-number observation in another file and another number in the same file. Duplicate occurrences count. Empty logs fail closed.

每条批准记录覆盖该文件中该编号的全部告警，截止日期按本地日历计算。审批真实性、工具版本、构建参数和扫描完整性需人工核实。缺少同号异文件、同文件异号对照项或日志为空时，工具拒绝判定。

| Exit | Meaning | 含义 |
|---|---|---|
| 0 | Valid report or expected comparison | 输入通过或差异符合预期 |
| 1 | High gate triggered or unexpected scan difference | 高级别门禁触发或差异异常 |
| 2 | Invalid input or insufficient evidence | 输入错误或证据不足 |
