import random
import simpy

ARRIVAL_RATE = 96 / 3600
BAG_DROP_MEAN = 63.45
BAG_DROP_RATE = 1 / BAG_DROP_MEAN
WTMD_MEAN = 5 ##Assumed time for WTMD since there is no end time
WTMD_RATE = 1 / WTMD_MEAN
RECLAIM_MEAN = 64.54 ##Assumed time for reclaim since there is no end time
RECLAIM_RATE = 1 / RECLAIM_MEAN
RUN_TIME = 3600 * 8 #8 Hours for testing

results = []

def passenger(env,bag_drop_server,wtmd_server,reclaim_server):
    record = {}
    record["arrival_time"] = env.now
    bag_drop_arrival_time = env.now

    with bag_drop_server.request() as req:
        yield req
        record["bag_drop_time"] = env.now - bag_drop_arrival_time
        yield env.timeout(random.expovariate(BAG_DROP_RATE))

    wtmd_arrival_time = env.now

    with wtmd_server.request() as req:
        yield req
        record["wtmd_time"] = env.now - wtmd_arrival_time
        yield env.timeout(random.expovariate(WTMD_RATE))

    reclaim_arrival_time = env.now

    with reclaim_server.request() as req:
        yield req
        record["reclaim_time"] = env.now - reclaim_arrival_time
        yield env.timeout(random.expovariate(RECLAIM_RATE))

    record["left_time"] = env.now
    record["total_time"] = record["left_time"] - record["arrival_time"]
    results.append(record)


def arrivals(env,bag_drop_server,wtmd_server,reclaim_server):
    while True:
        yield env.timeout(random.expovariate(ARRIVAL_RATE))
        env.process(passenger(env, bag_drop_server, wtmd_server, reclaim_server))


random.seed(42)
env = simpy.Environment()
bag_drop_server = simpy.Resource(env, capacity=2)
wtmd_server = simpy.Resource(env, capacity=1)
reclaim_server = simpy.Resource(env, capacity=2)
env.process(arrivals(env,bag_drop_server, wtmd_server, reclaim_server))
env.run(until=RUN_TIME)

print(f"Average Bag Drop Time: {sum([r['bag_drop_time'] for r in results]) / len(results):.2f} seconds")
print(f"Average WTMD Time: {sum([r['wtmd_time'] for r in results]) / len(results):.2f} seconds")
print(f"Average RECLAIM Time: {sum([r['reclaim_time'] for r in results]) / len(results):.2f} seconds")
print(f"Total Passengers: {len(results)}")
print(f"Average Total Time: {sum([r['total_time'] for r in results]) / len(results):.2f} seconds")