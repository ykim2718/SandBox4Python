"""
y, 2024.11.23
dynamic_priority.py
"""

from typing import Any
import operator
import heapq as hq


class DynamicAscendingPriority:
    """ y, 2024.11.22 - 23 """

    compare = operator.lt
    equal = operator.eq

    def __init__(self, key: Any, value: Any, name: str = '', use_acronym: bool = True):
        self.key = key
        self.value = value  # priority
        self.name = name or self.__class__.__name__
        if use_acronym:
            self.name = ''.join([char for char in self.name if char.isupper()])

    def __lt__(self, other):
        if self.equal(self.value, other.value):
            return self.compare(self.key, other.key)
        else:
            return self.compare(self.value, other.value)

    def __eq__(self, other):
        return self.value == other.value

    def __repr__(self):
        return f"{self.name}({self.key}:{self.value})"


class DynamicDescendingPriority(DynamicAscendingPriority):
    """
    y, 2024.11.22 - 23

    Examples
    --------
    >> DAP = DynamicAscendingPriority
    >> DDP = DynamicDescendingPriority
    >> a = [DAP(1, 2), DAP(2, 1), DAP(3, 0)]
    >> print(sorted(a))
        [DAP(3:0), DAP(2:1), DAP(1:2)]
    >> a = [DDP(1, 2), DDP(2, 1), DDP(3, 0)]
    >> print(sorted(a))
        [DDP(1:2), DDP(2:1), DDP(3:0)]
    """

    compare = operator.gt


DAP = DynamicAscendingPriority
DDP = DynamicDescendingPriority
a = [DAP(1, 2), DAP(2, 1), DAP(3, 0)]
print(sorted(a))  # [DAP(3:0), DAP(2:1), DAP(1:2)]
a = [DDP(1, 2), DDP(2, 1), DDP(3, 0)]
print(sorted(a))  # [DDP(1:2), DDP(2:1), DDP(3:0)]


class DynamicHeapPriority:
    """
    y, 2024.11.22

    Notes
    -----
    . Lazy Heap Queue Update; Deferred Sorting
    """

    def __init__(self):
        self.status = dict()  # Dict[int, Any], invalid key if value is None
        self.minpq = []  # List[Tuple[int, Any]]
        self.maxpq = []  # List[Tuple[int, Any]]

    def create(self, key: int, score):
        if key not in self.status:
            self.update(key, score)

    def read(self, nth: int, ascend=True) -> Any:
        pq = self.minpq if ascend else self.maxpq
        valid = []
        while len(valid) < nth and pq:
            priority = hq.heappop(pq)
            key, value = priority.key, priority.value
            if self.status[key] != value:  # invalid key
                continue
            if valid and valid[-1].key == key:
                continue  # skip duplicated key
            valid.append(priority)
        if len(valid) < nth:
            key = None
        else:
            key = valid[-1].key

        for x in valid:
            hq.heappush(pq, x)

        return key

    def update(self, key: int, value):
        assert value is not None, f"invalid {value=}"
        self.status[key] = value
        hq.heappush(self.minpq, DynamicAscendingPriority(key, value))
        hq.heappush(self.maxpq, DynamicDescendingPriority(key, value))

    def remove(self, key: int):
        self.status[key] = None

    def nlargest(self, nth: int):
        return self.read(nth, ascend=False)

    def nsmallest(self, nth: int):
        return self.read(nth, ascend=True)