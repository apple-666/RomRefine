#ifndef SENSOR_H
#define SENSOR_H

/* status points to a valid, aligned hardware register. */
void sensor_wait(volatile const unsigned *status);

#endif
