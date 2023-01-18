"""
y, 2023.1.17
multiprocessing - pool frame.py
https://superfastpython.com/multiprocessing-pool-map-chunksize
"""

import pandas as pd
import numpy as np
import math
import multiprocessing as mp
import os


def worker(index, frame, _count=[0]):
    frame['#'] = index
    frame['pid'] = os.getpid()
    frame['count'] = _count[0]
    _count[0] += 1
    return frame


if __name__ == '__main__':

    print(f"{os.getpid()=}")
    pool_count = 3
    frame = pd.DataFrame(dict(A=[0, 1, 2, 3, 4], B=[5, 6, 7, 8, 9]), index=list('abcde'))
    chunk_size = math.ceil(frame.shape[1] / pool_count)
    pool = mp.Pool(processes=pool_count)
    results = pool.starmap(worker, zip(range(pool_count), np.array_split(frame, pool_count)))
    pool.close()
    pool.join()
    a = pd.concat(results, axis=0)
    print(f"{a=}")
