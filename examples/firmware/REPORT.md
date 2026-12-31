# RomRefine

Scope: module · 2 files

- [src/sensor.c](src/sensor.c)
- [src/sensor.h](src/sensor.h)

## High (1)

### SENSOR-01 (observed)

[src/sensor.c:5](src/sensor.c#L5)

    while ((*status & 1u) == 0u) {

- Impact: If READY stays clear, the caller cannot service the next main-loop task.
- Fix: Bound the wait with a monotonic deadline and propagate a timeout to the caller.


## Medium (0)


## Low (0)

## History

No previous review supplied.
