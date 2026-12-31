#include "sensor.h"

void sensor_wait(volatile const unsigned *status)
{
    while ((*status & 1u) == 0u) {
        /* Wait for the ready flag. */
    }
}
