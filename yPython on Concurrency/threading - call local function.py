"""
y, threading - call local function.py, 2017.8.22

"""

import threading
import time


def main():

    def run_in_parallel(t_event):

        while not t_event.wait(1):
            print('run_in_parallel()', time.ctime())
            time.sleep(0.5)

    t_event = threading.Event()
    threading.Thread(target=run_in_parallel, args=(t_event,)).start()
    print('started ..')

    time.sleep(5)

    print('about to kill ..')
    t_event.set()


main()