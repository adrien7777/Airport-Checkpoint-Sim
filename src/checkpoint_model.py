import random
import simpy
import statistics
import logging, os

os.makedirs("logs", exist_ok=True)

logging.basicConfig(

    filename = "logs/sim.log",
    level = logging.INFO,
    format = "%(asctime)s %(levelname)s %(message)s",
)

SIM_START_HOUR = 5
SCENARIOS = {
    "normal": {"bag_drop_mean": 63.45, "reclaim_mean": 64.54, "patdown_mean": 24.5, "ETD_mean": 14.7, "bagcheck_mean": 62.0},
    "experimental": {"bag_drop_mean": 68.24, "reclaim_mean": 50.64, "patdown_mean": 20.3, "ETD_mean": 8.7, "bagcheck_mean": 56.3}

}

HOURLY_RATE = {5: 117.6, 6: 130.4, 7: 100.59, 8: 50.2, 9: 49.0,
                10: 8.86, 13: 17.0, 14: 107.50, 15: 128.2, 16: 90.2,
                17: 75.6, 18: 82.4}

BAG_DROP_MEAN = 63.45
BAG_DROP_RATE = 1 / BAG_DROP_MEAN
WTMD_MEAN = 5 ##Assumed time for WTMD since there is no end time
WTMD_RATE = 1 / WTMD_MEAN
RECLAIM_MEAN = 64.54 ##Assumed time for reclaim since there is no end time
RECLAIM_RATE = 1 / RECLAIM_MEAN
RUN_TIME = 3 * 60 * 60 #8 Hours for testing
PATDOWN_MEAN = 24.5 ##Assumed time for pat down since there is no end time
ETD_MEAN = 14.7 
BAGCHECK_MEAN = 62.0
P_WTMD2 = 0.138
P_WTMD3 = 0.007
P_PATDOWN = 0.089
P_ETD = 0.130
P_BAGCHECK = 0.072
PATDOWN_CAPACITY = 1
ETD_CAPACITY = 1
BAGCHECK_CAPACITY = 1


results = []

def passenger(env, bag_drop_server, wtmd_server, patdown_server, etd_server, reclaim_server, bagcheck_server, scenario):
    record = {}
    record["arrival_time"] = env.now
    bag_drop_arrival_time = env.now

    with bag_drop_server.request() as req:
        yield req
        record["bag_drop_time"] = env.now - bag_drop_arrival_time
        yield env.timeout(random.expovariate(1 /(scenario["bag_drop_mean"])))

    wtmd_arrival_time = env.now

    with wtmd_server.request() as req:
        yield req
        record["wtmd_time"] = env.now - wtmd_arrival_time
        yield env.timeout(random.expovariate(WTMD_RATE))

    if random.random() < P_WTMD2:
        wtmd2_arrival_time = env.now
        with wtmd_server.request() as req:
            yield req
            record["wtmd2_wait"] = env.now - wtmd2_arrival_time
            yield env.timeout(random.expovariate(1 / WTMD_MEAN))

        if random.random() < P_WTMD3:
            wtmd3_arrival_time = env.now
            with wtmd_server.request() as req:
                yield req
                record["wtmd3_wait"] = env.now - wtmd3_arrival_time
                yield env.timeout(random.expovariate(1 / WTMD_MEAN))

        else: 
                    record["wtmd3_wait"] = None

    else:
        record["wtmd2_wait"] = None
        record["wtmd3_wait"] = None


    if random.random() < P_PATDOWN:

        patdown_arrival_time = env.now
        with patdown_server.request() as req:
            yield req
            record["patdown_wait"] = env.now - patdown_arrival_time
            yield env.timeout(random.expovariate(1 / (scenario["patdown_mean"])))

    else:
        record["patdown_wait"] = None

    if random.random() < P_ETD:

        etd_arrival_time = env.now
        with etd_server.request() as req:
            yield req
            record["etd_wait"] = env.now - etd_arrival_time
            yield env.timeout(random.expovariate(1 / (scenario["ETD_mean"])))

    else:
        record["etd_wait"] = None

    reclaim_arrival_time = env.now

    with reclaim_server.request() as req:
        yield req
        record["reclaim_time"] = env.now - reclaim_arrival_time
        yield env.timeout(random.expovariate(1 / (scenario["reclaim_mean"])))

    if random.random() < P_BAGCHECK:
        bagcheck_arrival_time = env.now
        with bagcheck_server.request() as req:
            yield req
            record["bagcheck_wait"] = env.now - bagcheck_arrival_time
            yield env.timeout(random.expovariate(1 / (scenario["bagcheck_mean"])))

    else:
        record["bagcheck_wait"] = None

    record["left_time"] = env.now
    record["total_time"] = record["left_time"] - record["arrival_time"]
    results.append(record)


def arrivals(env,bag_drop_server,wtmd_server,patdown_server, etd_server, reclaim_server, bagcheck_server, scenario):
    while True:
        hour = SIM_START_HOUR + int(env.now // 3600)
        rate = HOURLY_RATE[hour] / 3600
        yield env.timeout(random.expovariate(rate))
        env.process(passenger(env, bag_drop_server, wtmd_server, patdown_server, etd_server, reclaim_server, bagcheck_server, scenario))

def run_simulation(seed):
    random.seed(seed)
    results.clear()


def run_once(seed, scenario_name):

    scenario = SCENARIOS[scenario_name]

    logging.info(f" Run start: seed = {seed}, scenario = {scenario_name}")

    random.seed(seed)
    results.clear()
    env = simpy.Environment()
    bag_drop_server = simpy.Resource(env, capacity=5)
    wtmd_server = simpy.Resource(env, capacity=1)
    reclaim_server = simpy.Resource(env, capacity=5)
    patdown_server = simpy.Resource(env, capacity=PATDOWN_CAPACITY)
    bagcheck_server = simpy.Resource(env, capacity=BAGCHECK_CAPACITY)
    etd_server = simpy.Resource(env, capacity=ETD_CAPACITY)
    env.process(arrivals(env, bag_drop_server, wtmd_server, patdown_server, etd_server, reclaim_server, bagcheck_server, scenario))
    env.run(until=RUN_TIME)

    mean_time = sum([r['total_time'] for r in results]) / len(results)

    logging.info(f" Run end: seed = {seed}, scenario = {scenario_name}, "
                 f" passengers = {len(results)}, mean total = {mean_time:.2f}")

    if len(results) == 0:
        logging.warning(f"Run had 0 passengers: seed={seed}, scenario={scenario_name}")
        return 0

    if mean_time > 200:
        logging.warning(f"Slow run: mean total={mean_time:.2f}s")

    return mean_time

run_once(42, "normal")

patdown_wait = [r["patdown_wait"] for r in results if r["patdown_wait"] is not None]
etd_wait = [r["etd_wait"] for r in results if r["etd_wait"] is not None]
bagcheck_wait = [r["bagcheck_wait"] for r in results if r["bagcheck_wait"] is not None]
wtmd2_wait = [r["wtmd2_wait"] for r in results if r["wtmd2_wait"] is not None]
wtmd3_wait = [r["wtmd3_wait"] for r in results if r["wtmd3_wait"] is not None]

print(f"Average Bag Drop Wait: {sum([r['bag_drop_time'] for r in results]) / len(results):.2f} seconds")
print(f"Average WTMD Wait: {sum([r['wtmd_time'] for r in results]) / len(results):.2f} seconds")

print(f"Passengers who went through WTMD2: {len(wtmd2_wait)}")
print(f"Average WTMD2 Time: {sum([r['wtmd2_wait'] for r in results if r['wtmd2_wait'] is not None]) / len([r for r in results if r['wtmd2_wait'] is not None]):.2f} seconds")

if len(wtmd3_wait) > 0:
    print(f"Passengers who went through WTMD3: {len(wtmd3_wait)}")
    print(f"Average WTMD3 Time: {sum([r['wtmd3_wait'] for r in results if r['wtmd3_wait'] is not None]) / len([r for r in results if r['wtmd3_wait'] is not None]):.2f} seconds")

print(f"Passengers who went through Pat-Down: {len(patdown_wait)}")
print(f"Average Pat-Down Time: {sum([r['patdown_wait'] for r in results if r['patdown_wait'] is not None]) / len([r for r in results if r['patdown_wait'] is not None]):.2f} seconds")

print(f"Passengers who went through ETD: {len(etd_wait)}")
print(f"Average ETD Time: {sum([r['etd_wait'] for r in results if r['etd_wait'] is not None]) / len([r for r in results if r['etd_wait'] is not None]):.2f} seconds")

print(f"Average RECLAIM Time: {sum([r['reclaim_time'] for r in results]) / len(results):.2f} seconds")

print(f"Passengers who went through bag check: {len(bagcheck_wait)}")
print(f"Average Bag Check Time: {sum([r['bagcheck_wait'] for r in results if r['bagcheck_wait'] is not None]) / len([r for r in results if r['bagcheck_wait'] is not None]):.2f} seconds")

print(f"Total Passengers: {len(results)}")
print(f"Average Total Time: {sum([r['total_time'] for r in results]) / len(results):.2f} seconds")

normal_averages = [run_once(s, "normal") for s in range(1,21)]
print(f"Mean total time over 20 runs for normal: {statistics.mean(normal_averages):.2f} seconds")
print(f"Spread over 20 runs for normal: {statistics.stdev(normal_averages):.2f} seconds")

exp_averages = [run_once(s, "experimental") for s in range(1,21)]
print(f"Mean total time over 20 runs for exp: {statistics.mean(exp_averages):.2f} seconds")
print(f"Spread over 20 runs for exp: {statistics.stdev(exp_averages):.2f} seconds")

mode_diff = [normal - exp for normal, exp in zip(normal_averages, exp_averages)]


print(f" Mean difference between lanes: {statistics.mean(mode_diff):.2f} seconds")
print(f" Spread between lanes: {statistics.stdev(mode_diff):.2f} seconds")

print(f" Experimental is faster in {sum(d > 0 for d in mode_diff)} of 20 runs")