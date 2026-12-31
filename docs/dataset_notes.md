# Dataset Notes: Airport Security Checkpoint Data (4TU)

## Overview
- **Source:** 4TU.ResearchData, "Airport Security Checkpoint Data" ( Janssen et al. 2020)
- **Collected at:** Rotterdam The Hague Airport
- **Purpose:** published with the paper "Data-driven Analysis of Airport Security Checkpoint Operations" (Aerospace, 2020)
- **Files in data/raw/:**
 - `README.pdf`: description of the dataset
 - `security_checkpoint_data.xlsx`: the data
- **Sheets:** one sheet per day (13 days): [tab names, e.g. 2018_12_18a, etc) 


## 1. Columns and units

| Spreadsheet column | README name | Meaning | Unit | Type |
|---|---|---|---|---|
|Lane Number | Not described | Which security lane the passenger used | None | category
|Date | Date | Day that the passenger was recorded  | dd/mm/yyyy | Date
|Business, Senior, Family, Young, PRM, regular | b, s, f, y, p, r | Each passenger grouping | None | Indicator (yes/no)
|Experience | J | The level of experience that a passenger has | None | Indicator (experienced/not experienced) 
|Time Start Baggage Drop Off | K | The time that the passenger starts to drops their luggage off | Seconds since midnight | Timestamp
|Number of Boxes | L | The number of boxes that each passenger used during baggage check | Boxes | Count
|Time End Baggage Drop-Off | M | The time that a passenger picks their luggage up after the check | Seconds since mindight | Timestamp 
|Time Start WTMD 1, 2, 3 | N, O , P | The first, second, and third time that a passenger walks through a metal detector | Seconds since midnight | Timestamp
|Time Start WTMD Check | Q | The starting time that the passenger receives a patdown | Seconds since midnight | Timestamp
|Time End WTMD Check | R | The ending time that the passenger receives a patdown | Seconds since midnight | Timestamp
|Time Start ETD Check | S | The starting time that the passenger receives an explosive trace detection check | Seconds since midnight | Timestamp
|Time End ETD Check | T | The ending time that the passenger receives an explosive trace detection check | Seconds since midnight | Timestamp
|Time Start Baggage reclaim | U | The time the passenger starts to reclaim their luggage | Seconds since midnight | Timestamp
|Time End Baggage Reclaim | V | The time the passenger ends to reclaim their luggage | Seconds since midnight | Timestamp
|Group Size | W | The size of the group that passenger is traveling with | Passengers | Count
|Time Start Baggage Check | X | The starting time that the passenger receives a baggage check | Seconds since midnight | Timestamp
|Time End Baggage Check | Y | The ending time that the passenger receives a baggage check | Seconds since midnight | Timestamp
 

## 2. Arrival times or only durations?

- The data racords timestamps (seconds since midnight) for the start and end times of each stage
- Durations can be calculated by subtraction (end - start)
- **Queue entry time record?** [no]
- First timestamp is at beginning of baggage drop and when service is started, not when the passenger joined the line. Generate arrivals randomly, at a rate estimated from passengers per hour


## 3. Stages and number of passenger

- **Stages, in order:**
 1. Baggage Drop: everyone
 2. Metal Detector Walkthrough 1st, 2nd, 3rd: everyone; some passengers pass through multiple times
 3. Explosive Trace Detection: some people
 4. Baggage Reclaim: everyone
 5. Additional Baggage Check: some people

## 4. Licence and citation

-**Licence** CC by 4.0 (Sharing allowed with credit to the authors)
-**Can I commit the data to Github?** Yes, with the citation in the README file
- **DOI:** 10.4121/uuid:6246e6a6-d149-420f-a6a4-7afd08f154b5
- **Citation:** Janssen, S.; van der Sommen, R.; Dilweg, A.; Sharpanskykh, A. (2020).
  Airport Security Checkpoint Data. Version 1. 4TU.ResearchData. Dataset.
  https://doi.org/10.4121/uuid:6246e6a6-d149-420f-a6a4-7afd08f154b5

## 5. Data Quality Notes:- 

- Data is split into one sheet per day so data will need to be combined in code with a "day" column.
- Queue start times are not kept on track thus arrivals will be generated.
- Stages that only some passengers go on such as WTMD check will have a blank value for everyone else.

## 6. Open Questions:

- WTMD start times are recorded but end times are not thus we are not able to measure the duration of this stage.
- Some stages such as WTMD check will not be used some users thus there will be a blank value for this stages for everyone else.
- Date is written out dd/mm//yyyy, may cause issues with panda.

- Missing Row (Resolved!): 2405 - 2 negatives - 2403 expected but the count echoed 2402. Where did the extra row go?

One of the rows (2018_02_23, row 237) has no time start or time end baggage statistics so it was dropped by dropna.
2405 -> 2404 -> 2402


- Max outlier (Resolved!): the max service time is 36 079 seconds (about 10 hours). Is it a data entry error?

Yes, it was a data entry error. Raw start data was 0161821 and end was 161940. Hours differ by exactly 10 hours and
min/sec by 79s so that end time was mistyped (161 instead of 061). Rule is now remove service times that are greater
than 600s (MAX_SERVICE_TIME). The next longest time for service was 330s so 600s leaves ample room for slow passengers.
Removed 1 row from Bag Drop. Before/after: mean 80.5 → 65.5 s, std 735.7 → 36.4 s, max 36,079 → 330 s

- Zero minimum: the minimum service time recorded was 0 s. Is a 0 second bag drop real or an error

0 second bag drop was not real, there was 3 boxes assigned and other passengers with similar box sums had minimum 2 second
or 3 second times. Rule: removed passenger rows with a bag drop time of less than 1 second (MIN_SERVICE_TIME). Removed
1 row from Bag-Drop.

- For more detail, run notebook/service_times.py and see the information

- Summary:

Bag-drop cleaning: 2405 -> 2404 (1 missing their time) 2404 -> 2402 (2 negative times) 2402 -> 2401 (1 time over the max) 
2401 -> 2400 (Removed 1 row with 0 second service time).

## Service Times

- Normal versus Experimental

Bag drop similar (median 58 vs 60 s). Reclaim much faster on experimental days (median 55 → 39 s, mean 64.5 → 50.6 s, about −29%). Model reclaim separately per setup.


## Reclaim

Cleaning:
- Text in time columns: 2 rows had notes instead of times
  ("girlfriend reclaims baggage", "reclaim by daughter"):
  bags picked up by someone else. Converted with
  pd.to_numeric(errors="coerce") → became NaN → removed by dropna.
- Missing (including the 2 text rows): ___ removed by dropna.
- Negatives: 1 removed.
- Too long (> 600 s): 1 removed.
- Too short (< 1 s): 4 removed (0 s times). Not investigated
  individually; assumed recording errors, same rule as bag drop.
- Final count: 2,388.

Results (after cleaning):
- mean 58.4 s, median 48.2 s, std 48.2 s, min 1.0 s, max 445.0 s

Future model note: some passengers' bags are reclaimed by
another group member.

## Pat-down (WTMD check)

- Columns 'Time Start WTMD Check' / 'Time End WTMD Check'
- Rows: 213 (started and ended, removed: 0)
- Overall: ## Pat-down (WTMD check)
- Columns: `Time Start WTMD check` / `Time End WTMD check`
- Rows: 214 started → 213 after cleaning (removed: 1 missing end time)
- Overall: mean 22.4 s, median 21 s, std 18.6, n = 213
- Normal: mean 24.5 s, median 22 s (n = 107) · Experimental: mean 20.3 s, median 19 s (n = 106)
- Notes: slightly right-skewed; experimental a bit faster, small sample
- Model input: 24.5 s (normal mean)

## ETD check
- Columns: `Time Start ETD check` / `Time End ETD check`
- Rows: 313 started → 308 after cleaning (removed: 4 missing end time, 1 invalid time)
- Overall: mean 12.1 s, median 7 s, std 15.4, n = 308
- Normal: mean 14.7 s, median 8 s (n = 177) · Experimental: mean 8.7 s, median 4 s (n = 131)
- Notes: strongly right-skewed (most swabs quick, a few long); experimental much faster
- Model input: 14.7 s (normal mean)

## Baggage check
- Columns: `Time Start Baggage Check` / `Time End Baggage Check`
- Rows: 174 started → 168 after
- Overall: mean 59.7 s, median 42 s, std 53.7, n = 168
- Normal: mean 62.0 s, median 46 s (n = 101) · Experimental: mean 56.3 s, median 36 s (n = 67)
- Notes: right-skewed; experimental a bit faster, smallest sample of all stages
- Model input: 62.0 s (normal mean)

## Routing Probabilities

This is the share of all passengers.

First WTMD 99.8% (sanity check; ~5 missing, incl. blank row 235), WTMD 2 13.8%, WTMD 3 0.1% (roughly 0.7% of WTMD 2),
pat-downs were 8.9%, ETD 13.0%, baggage check 7.2%. Normal days versus experimental days differed by less than 
~2 percentage points (largest difference: pat-down 8.0% normal vs. 10.0% experimental), so the model uses on overall set for both scenarios.  

## Arrival Rates
Calculated per session (passenger divided by session length), to avoid partial-hour miscalculation

- **Normal (one-lane) sessions:** ~96 passengers/hour (one every ~37.5 s; λ ≈ 0.0267/s)
- **Experimental days (both lanes combined):** Dec 6 ~248/h, Dec 17 ~199/h, Dec 18 ~279/h

Notes:
- Experimental days were early morning sessions so (~5-7 am), which are the airport's busiest period, so not directly comparable to normal sessions which occurred during afternoon and morning
- These are service start times, not arrival start times so busy periods may not be well represented

## Arrival Rates by Hour

- Arrival = bag-drop start time; hour = start_s // 3600
- Problem: sessions cover only 1–3 hours and often stop mid-hour, so raw counts understate busy hours
- Method: per session, recording window = first to last arrival; observed time per hour = overlap of window and clock hour; rate = total passengers ÷ total hours observed (summed across sessions)
- Rates (passengers/hour): 5 am 117.6 · 6 am 130.4 (peak) · 7 am 100.6
- Other hours: 8–10 am and 1 pm from one session only (10 am = 3 passengers); 11 am–12 pm not observed; afternoon 2–3 pm ~107–128
- Model uses 5–8 am only (best-covered hours); SIM_START_HOUR = 5, RUN_TIME = 3 h
- Assumptions: a/b sheets covering the same hours are treated as separate lanes and rate is per lane
- - Result: mean total time 146.3 s (std 6.8 s, 20 runs) vs 144.5 s with flat 96/h rate; difference smaller than spread

## Flowchart Assumptions

1. Failed checks are not considered:

Passengers receiving a patdown or an ETD check automatically clears it and continues on to baggage reclaim. 
Secondary screenings or inspection failures are not accounted.

2. Pat-down selection is not caused by failed WTMDs:

Passengers who walked through the metal detector numerous times were not more likely to receive a WTMD check.
Selection for the patdown appears random alongside the ETD.

3. X-ray scanning isn't timed:

Bag screening is shown on the diagram but the dataset has no X-ray times. So it is assumed that luggage will meet
passengers by the time they are done with their security checks. 

## Capacity

- Method: per day, +1 value at each service start, and a -1 at each service end.
- Max at once per day found for bag drop was between 3-7 while for reclaim was 4-7.
- Time at each busy level (on busiest day) mostly 1-3 serversl 6-7 only occured for a few seconds.
- Rule chosen: picking the level covering 98% of the observed time
- Thus bag drop was chosen to be 5 and reclaim to be 5 as well
- Model previously assumed 2 servers, overestimating bag-drop queueing.

## Scenario Comparison (5 to 8 am, 20 replications)

The experimental lane layout actually reduced mean time through the checkpoint from 146.3s to 134.4s ( about -11.9s)
and was faster in 20 of 20 runs. The standard error of the difference is about 1.7s so the improvement is very unlikely
to be due to random chance. The gain comes from faster reclaim time (-14s) and is partly offset by a slower bag drop (+5s).
Assumptions: routing %, WTMD time and capacities are the same in both scenarios and same seeds used for both.

![Normal vs experimental](../results/scenario_comparison.png)

Experimental lanes are about 12 seconds faster on average and vary less between runs.
