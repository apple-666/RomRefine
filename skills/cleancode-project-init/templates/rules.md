# Translate requirements into checks

Write one observable invariant per string in rules. Include a threshold only when a requirement supplies it.

- "When the peripheral clock is gated, the poll must return an error before the next scheduler tick."
- "Only the DMA completion handler transfers ownership to the consumer."
- "Reset recovery must leave the actuator disabled until the first valid sample."

For each rule identify an entry point, a failure injection, an expected result and the document that sets the limit. Keep uncertain limits in the handoff notes.
