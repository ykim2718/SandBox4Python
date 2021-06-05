"""
y, threading - barrier.py, 2017.10.5

http://inst.eecs.berkeley.edu/~cs61a/book/chapters/streams.html#barriers

"""

import threading

counters = [0, 0]
barrier = threading.Barrier(2)

def count(thread_num, steps):

    for i in range(steps):
        other = counters[1 - thread_num]
        barrier.wait()  # wait for reads to complete
        counters[thread_num] = other + 1
        barrier.wait()  # wait for writes to complete

def threaded_count(steps):

    other = threading.Thread(target=count, args=(1, steps))
    other.start()
    count(0, steps)
    print('counters:', counters)

threaded_count(10)