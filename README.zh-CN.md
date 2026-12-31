![RomRefine 嵌入式固件审查](docs/assets/romrefine.svg)

[English](README.md) · [示例报告](examples/firmware/REPORT.md) · [审查清单](skills/embedded-code-review/references/defect-patterns.md) · [发布记录](CHANGELOG.md)

**传感器断开后，主循环还能继续运行吗？** RomRefine 帮助 AI 或人工审查者从固件需求追到具体源码行。生成报告前，本地 Python 工具会重新核对审查范围、源码哈希和证据行。

三个技能分别负责项目接入、嵌入式 C/C++ 审查、PC-lint Plus 豁免核验。命令行只依赖 Python 标准库，不调用模型、不上传源码，也不运行扫描器。使用 AI 时，请先核对所选助手的数据处理方式。

## 一分钟试用

使用 Python 3.11 及以上版本和 UTF-8 终端。示例使用人工标注，无需模型密钥、开发板或 PC-lint 许可证。

```sh
git clone https://github.com/apple-666/RomRefine.git
cd RomRefine/examples/firmware
python demo.py > sample.json
python ../../tools/romrefine.py report sample.json
python ../../tools/romrefine.py lint-diff before.json after.json approvals.json
```

预期在 [sensor.c 第 5 行](examples/firmware/src/sensor.c#L5) 看到一条 High 告警。模拟日志中恰好消除一条目标告警，保留两条对照告警。生成 sample.json 后改动示例源码，再生成报告，工具会拒绝过期快照。可对照[样例报告](examples/firmware/REPORT.md)。

## 接入工程

把本仓库放在固件工程之外，将对应的 SKILL.md 和工具绝对路径告诉助手。支持按目录发现技能的宿主可以分别加载 skills 下的三个子目录，保留配套模板和参考文档。工具留在本仓库。

| 入口 | 可以直接发给助手的请求 |
|---|---|
| [项目初始化](skills/cleancode-project-init/SKILL.md) | 配置传感器驱动及其公共头文件的模块审查，保留已有规则。 |
| [嵌入式审查](skills/embedded-code-review/SKILL.md) | 审查自 HEAD~1 以来的已跟踪变更，核对中断和超时路径，返回证据及未查范围。 |
| [豁免核验](skills/pclint-whitelist/SKILL.md) | 对比两次标准化扫描结果，核对文件级批准记录，列出意外消失和新增的告警。 |

审查顺序为配置工程、生成范围与哈希、人工或 AI 分析、提交证据、生成报告。豁免核验是独立流程。

从固件工程根目录运行下列命令，将 TOOL 换为 tools/romrefine.py 的绝对路径。增量分析需要 Git。

```sh
python TOOL init
python TOOL plan --base HEAD~1
# 让审查者按本次计划生成 findings.json
python TOOL report findings.json --base HEAD~1 --previous prior.json --fail-high > REVIEW.md
```

首次执行省略 --previous。报告保存在固件根目录便于跳转。详见[字段和用法](docs/workflow.md)。普通模块审查省略两处 --base。只比较已跟踪变更可能漏掉新增未跟踪文件。发现历史告警未出现时，先核实复查范围。

## 验证与限制

在仓库根目录运行 `python -m unittest discover -s tests -v`。测试覆盖配置、增量范围、报告、历史状态以及模拟日志对比。CI 还会重新生成示例报告。示例不能证明 AI 检出率，报告也不能替代硬件测试或安全认证。

[贡献指南](CONTRIBUTING.md) · [私有源码保护](SECURITY.md) · [Apache-2.0](LICENSE)
