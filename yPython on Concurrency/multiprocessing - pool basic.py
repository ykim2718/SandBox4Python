"""
y, 2020.3.4, 8.23
multiprocessing - pool basic.py
https://stackoverflow.com/questions/38271547/when-should-we-call-multiprocessing-pool-join
"""

import time
import os
from multiprocessing import Pool
import math


def do_work(x):
    if False:
        time.sleep(x * 0.5)
    else:
        for j in range(int(x) * 1000 + 1):
            math.factorial(j)
    print(f"pid {os.getpid()}: x={x}")
    return x ** 2


if __name__ == '__main__':

    pool = Pool(3)
    start_time = int(time.time())
    results = pool.map(do_work, reversed(range(0, 5)))  # map() returns a sync result
    print(f"results={results}")
    print(f"pooled at {time.time() - start_time:.4g}")
    pool.close()
    print(f"closed at {time.time() - start_time:.4g}")
    pool.join()
    print(f"joined at {time.time() - start_time:.4g}")
    print(f"done .. {time.time() - start_time:.4g} sec")
