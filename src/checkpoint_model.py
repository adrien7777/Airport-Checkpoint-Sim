import random
import simpy

ARRIVAL_RATE = 96 / 3600
BAG_DROP_MEAN = 63.45
BAG_DROP_RATE = 1 / BAG_DROP_MEAN
WTMD_MEAN = 5 ##Assumed time for WTMD since there is no end time
WTMD_RATE = 1 / WTMD_MEAN
RUN_TIME = 3600 #1 Hour for testing

bag_drop_times = []
WTMD_times = []

def passenger(env,bag_drop_server,wtmd_server):
    bag_drop_arrival_time = env.now

    with bag_drop_server.request() as req:
        yield req
        bag_drop_times.append(env.now - bag_drop_arrival_time)
        yield env.timeout(random.expovariate(BAG_DROP_RATE))

    wtmd_arrival_time = env.now

    with wtmd_server.request() as req:
        yield req
        WTMD_times.append(env.now - wtmd_arrival_time)
        yield env.timeout(random.expovariate(WTMD_RATE))


def arrivals(env,bag_drop_server,wtmd_server):
    while True:
        yield env.timeout(random.expovariate(ARRIVAL_RATE))
        env.process(passenger(env, bag_drop_server, wtmd_server))


random.seed(42)
env = simpy.Environment()
bag_drop_server = simpy.Resource(env, capacity=2)
wtmd_server = simpy.Resource(env, capacity=1)
env.process(arrivals(env,bag_drop_server, wtmd_server))
env.run(until=RUN_TIME)

print(f"Average Bag Drop Time: {sum(bag_drop_times)/len(bag_drop_times):.2f} seconds")
print(f"Average WTMD Time: {sum(WTMD_times)/len(WTMD_times):.2f} seconds")