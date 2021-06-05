"""
y, 2016.8.10, Multiprocessing - remote manager.py
17.2. multiprocessing — Process-based parallelism
17.2.2.7.3. Using a remote manager
https://docs.python.org/3.3/library/multiprocessing.html
"""
from multiprocessing.managers import BaseManager
import queue

queue = queue.Queue()


class QueueManager(BaseManager): pass


QueueManager.register('get_queue', callable=lambda: queue)
m = QueueManager(address=('', 50000), authkey=b'abracadabra')
s = m.get_server()
s.serve_forever()
