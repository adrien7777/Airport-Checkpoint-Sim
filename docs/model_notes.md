# Model Notes

## Model v0.1 (bag drop into WTMD, normal day inputs)

- 1 bag-drop server produced a utilization p = 1.68, unstable. The average wait for 1 hour was
588s while 8 hours produced a wait time of 5 561s.

- 2 bag-drop servers produced a utilization of p = 0.84, stable. The average wait times was roughly 20s for 1 hour and 
162s for 8 hours.

- WTMD wait under 1s so bag drop was the bottle neck (WTMD mean of 5 is assumed since no end data)

- TODO: estimate real bag-drop capacity from overlapping bag-drop times in the data.
