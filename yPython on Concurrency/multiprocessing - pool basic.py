"""
y, 2020.3.4, 8.23; 2022.2.22
multiprocessing - pool basic.py
https://stackoverflow.com/questions/38271547/when-should-we-call-multiprocessing-pool-join
"""

import time
import os
import multiprocessing as mp
import math


def worker(x):
    if False:
        time.sleep(x * 0.5)
    else:
        for j in range(int(x) * 1000 + 1):
            math.factorial(j)
    print(f"pid {os.getpid()}: {x=}")
    return x ** 2


if __name__ == '__main__':

    pool = mp.Pool(processes=3)
    results = pool.map(worker, reversed(range(0, 5)))  # map() returns a sync result
    print(f"{results=}")
    pool.close()
    pool.join()
