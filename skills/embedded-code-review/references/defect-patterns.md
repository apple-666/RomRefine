# Firmware review matrix

Each row pairs a possible failure with a falsification step and an observable test. Apply only rows relevant to the active target.

| Area | Trace | What could disprove it? | Suggested regression |
|---|---|---|---|
| Polling and time | Busy wait, retry path, failure return | External deadline that actually interrupts this path | Hold READY low through deadline |
| Counter wrap | Compare timestamp widths and signed promotions | Bounded elapsed-time arithmetic over the allowed interval | Start near rollover |
| MMIO | Read-modify-write, reserved bits, write-one-to-clear, read-to-clear | Dedicated set/clear register used correctly | Model two flags arriving together |
| Interrupts | ISR priority, blocking calls, shared updates | Mask covers every writer and restores the previous state | Preempt each update boundary |
| RTOS | Lock order, ownership, priority inversion, queue backpressure | Proven lock hierarchy and bounded waits | Saturate queue with slow consumer |
| DMA and caches | Buffer ownership, lifetime and maintenance range | Coherent mapping or documented handoff | Reuse a descriptor at completion |
| State machines | Timeout, abort, reset and retry edges | All reachable error states have an exit | Inject reset in each transition |
| Data representation | Units, signedness, alignment, narrowing and byte order | Range proof at all callers | Exercise minimum, maximum and sentinel |
| Memory budget | Stack depth, recursion, task stacks, heap fragmentation | Measured high-water plus interrupt nesting margin | Exercise deepest valid call path |
| ROM and RAM | Duplicated constants, section placement, retained tables | Linker map shows folding or intentional placement | Compare map sizes on identical builds |
| Power | Clock enable order, sleep entry race, wake source | Independent wake circuit and retained state | Deliver an event during sleep entry |
| C++ lifetime | Static initialization order, deferred callback target | Proven lifetime and cancellation ordering | Destroy owner with queued callback |

High requires a supported path to loss of service, corruption or a missed critical deadline. Medium indicates recoverable malfunction or a violated documented margin. Low covers localized, bounded costs and maintenance issues with a concrete consequence. Keep hypothetical hazards without supporting evidence in questions.
