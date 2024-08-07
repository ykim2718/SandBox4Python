"""
2024.8.5
threading - flag.py
"""

import threading
import time

my_flag = threading.Event()
my_stop_flag = threading.Event()


def f(flag=None, stop_flag=None):

    while not stop_flag.is_set():
        print(f"{flag.is_set()=}")
        time.sleep(0.7)
        if flag.is_set():
            flag.clear()
            print('flag.clear()')
        else:
            flag.set()
            print('flag.set()')


t = threading.Thread(target=f, kwargs=dict(flag=my_flag, stop_flag=my_stop_flag))
t.start()
time.sleep(1)
my_flag.set()
print('my_flag.set() ... main')
time.sleep(5)
my_stop_flag.set()
print('my_stop_flag.set() ... main')
t.join()