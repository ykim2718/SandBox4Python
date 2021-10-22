"""
y, 2021.10.22
threading - communication.py
https://www.geeksforgeeks.org/python-communicating-between-threads-set-1/
"""

from queue import Queue
from threading import Thread
import time


# A thread that produces data
def producer(out_q):
    while True:
        # Produce some data
        data = 'producer data at ' + str(time.ctime())
        print(data)
        out_q.put(data)
        time.sleep(2)


# A thread that consumes data
def consumer(in_q):
    while True:
        # Get some data
        data = in_q.get()
        # Process the data
        print(data + ' << seen at consumer()')
        # Indicate completion
        in_q.task_done()


# Create the shared queue and launch both threads
q = Queue()
t1 = Thread(target=consumer, args=(q,))
t2 = Thread(target=producer, args=(q,))
t1.start()
t2.start()

# Wait for all produced items to be consumed
q.join()
