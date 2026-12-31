# Establish the operating model

| Question | Evidence to inspect | If missing |
|---|---|---|
| Which code is active? | Target defines, include order, linker map, generated configuration | Separate variants and mark unknown branches |
| What runs concurrently? | Vector table, priorities, scheduler config, queue ownership | Draw possible preemption points |
| Which accesses have side effects? | Register descriptions, access qualifiers, HAL implementation | Avoid asserting readback semantics |
| What is the deadline? | Clock source, timer counter width, task budget, watchdog window | Report missing bounds without inventing timings |
| Which objects survive return? | Link sections, static allocation, DMA descriptors, cache policy | Flag lifetime assumptions for verification |

Record board revision, compiler, optimization flags and unit conventions when available. Capture the smallest evidence needed to explain a failure. Never paste credentials or proprietary register tables into public examples.
