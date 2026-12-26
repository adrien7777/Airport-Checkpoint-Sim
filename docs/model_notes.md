# Model Notes

## Model v0.1 (bag drop into WTMD, normal day inputs)

- 1 bag-drop server produced a utilization p = 1.68, unstable. The average wait for 1 hour was
588s while 8 hours produced a wait time of 5 561s.

- 2 bag-drop servers produced a utilization of p = 0.84, stable. The average wait times was roughly 20s for 1 hour and 
162s for 8 hours.

- WTMD wait under 1s so bag drop was the bottle neck (WTMD mean of 5 is assumed since no end data)

- TODO: estimate real bag-drop capacity from overlapping bag-drop times in the data.

## Model v0.2 (bag drop into WTMD into reclaim, capacities 2 / 1 / 2, normal-day inputs, 8h, seed 42)

- 719 passengers finished
- avg waits: bag drop 147 s, WTMD 0.6 s, reclaim 81 s
- avg total time 363 s (≈ 6 min); matches sum of waits + mean service times
- bag drop is the bottleneck (~40% of total time)
- single run is noisy (reclaim 81 s vs ~180 s M/M/2 theory) → TODO: run multiple seeds (replications)
- TODO: estimate real bag-drop and reclaim capacities from data

## Model v0.3

- Capacities from data (overlap analysis, 98% rule): bag drop 5, reclaim 5.
- Pat-down, ETD, baggage check capacities are all 1 (assumed, not measured).
- Branches: pat down 8.9%, ETD 13.0%, baggage check 7.2% (after reclaim).
- WTMD repeat walks: 2nd one is 13.8%, 3rd 0.7% of those; same WTMD resource.
- Result: mean total time 144.5s, std 2.5s over 20 replications.
- Bag-drop queue from v0.2 (~147s) disappeared once capacity matched the data.
