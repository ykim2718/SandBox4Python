"""
y, 2025.2.7
https://www.w3schools.com/dsa/dsa_algo_graphs_traversal.php
"""


from typing import Any, Set, List, Tuple, Callable
from collections import defaultdict, deque
import itertools
import heapq


class Graph:
    def __init__(self, directed: bool = True):
        self._graph = defaultdict(list)
        self.directed = directed

    def add_node(self, node: Any, neighbor: Any, weight: float | int = 1):
        if neighbor in [n[0] for n in self._graph[node]]:
            raise AssertionError(f"detected duplicated {neighbor=} in {node=}")
        self._graph[node].append((neighbor, weight))

    def add_nodes(self, node: Any, neighbors: Set | List | Tuple, weights: List | Tuple = None):
        assert len(neighbors) == len(set(neighbors))
        assert len(neighbors) == len(weights) if weights else 1
        if weights is None:
            weights = [1] * len(neighbors)
        for neighbor, weight in zip(neighbors, weights):
            self.add_node(node, neighbor, weight)

    def add_reverse_nodes(self):
        for node, neighbors in self._graph.items():
            for neighbor, weight in neighbors:
                self.add_node(neighbor, node, weight)

    def neighbors(self, node) -> list:
        return [n[0] for n in self._graph[node]]

    def weights(self, node) -> list:
        return [n[1] for n in self._graph[node]]

    @property
    def graph(self) -> Any:
        return self._graph

    @property
    def nodes(self) -> Any:
        return list(self._graph)

    @property
    def sanity(self) -> bool:
        a = [n[0] for n in itertools.chain(*self._graph.values())]
        return set(self._graph).issuperset(a)

    @property
    def is_cyclic(self) -> bool:
        """
        To detect a cycle in a directed graph, you can use Depth-First Search (DFS)
        For an undirected graph, you can modify the DFS approach
        """

        if self.directed:
            return self.is_cyclic_directed_graph
        else:
            return self.is_cyclic_undirected_graph

    @property
    def is_cyclic_directed_graph(self):

        def _cyclic(v, visited, recursive_stack):  # vertex node
            visited.add(v)
            for neighbor in self.neighbors(v):
                if neighbor not in visited:
                    if _cyclic(neighbor, visited, recursive_stack):
                        return True
                elif neighbor not in recursive_stack:
                    return True
            recursive_stack.add(v)
            return False

        visited = set()
        recursive_stack = set()
        for node in list(self._graph):
            if node not in visited:
                if _cyclic(node, visited, recursive_stack):
                    return True
        return False

    @property
    def is_cyclic_undirected_graph(self):

        def _cyclic(v, visited, parent):  # vertex node
            visited.add(v)
            for neighbor in self.neighbors(v):
                if neighbor not in visited:
                    if _cyclic(neighbor, visited, v):
                        return True
                elif neighbor != parent:
                    return True
            return False

        visited = set()
        for node in list(self._graph):
            if node not in visited:
                if _cyclic(node, visited, None):
                    return True
        return False

    def bfs(self, node: Any, func: Callable):
        """breadth first search"""

        assert callable(func)
        visited = {node}
        queue = deque([node])

        while queue:
            v = queue.popleft()
            func(v)

            for neighbour in self.neighbors(v):
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)

    def dfs(self, node: Any, func: Callable):
        """depth first search"""

        visited = set()

        def _dfs(node: Any):
            if node not in visited:
                func(node)
                visited.add(node)
                for neighbour in self.neighbors(node):
                    _dfs(neighbour)

        _dfs(node)

    def bfs_shortest_path(self, start, goal) -> list:
        queue = deque([(start, [start])])
        while queue:
            (vertex, path) = queue.popleft()
            for next_vertex in set(self._graph[vertex]) - set(path):  # vertex: node
                next_vertex = next_vertex[0]
                if next_vertex == goal:
                    return path + [next_vertex]
                else:
                    queue.append((next_vertex, path + [next_vertex]))

    def dijkstra(self, start) -> dict:
        """
        References
        ----------
        [1] copilot:
            Dijkstra's Algorithm is suitable for weighted graphs where all edge weights are non-negative.
        """

        graph = self._graph
        heap = [(0, start)]
        distances = {node: float('infinity') for node in graph}
        distances[start] = 0
        while heap:
            current_distance, current_node = heapq.heappop(heap)
            if current_distance > distances[current_node]:
                continue
            for neighbor, weight in graph[current_node]:
                distance = current_distance + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    heapq.heappush(heap, (distance, neighbor))
        return distances

    def bellman_ford(self, start) -> dict:
        """
        References
        ----------
        [1] copilot:
            The Bellman-Ford algorithm can be applied to both directed and undirected graphs, similar to
            Dijkstra's algorithm. However, Bellman-Ford has the added advantage of being able to handle graphs with
            negative weight edges, making it more versatile
        """
        graph = self._graph

        # Step 1: Initialize distances
        distances = {node: float('infinity') for node in graph}
        distances[start] = 0

        # Step 2: Relax edges repeatedly
        for _ in range(len(graph) - 1):
            for u in graph:
                for v, weight in graph[u]:
                    if distances[u] + weight < distances[v]:
                        distances[v] = distances[u] + weight

        # Step 3: Check for negative-weight cycles
        for u in graph:
            for v, weight in graph[u]:
                if distances[u] + weight < distances[v]:
                    raise ValueError("Graph contains a negative-weight cycle")

        return distances


directed = True
g = Graph(directed=directed)
g.add_nodes('D', ['A', 'E'], [2, 3])
g.add_nodes('E', ['A'], [2])
g.add_nodes('A', ['C'], [3])
g.add_nodes('C', ['F', 'G'], [2, 3])
g.add_node('F', 'B', 2)
g.add_node('B', 'C', 1)
g.add_nodes('G', [])
if not directed:
    g.add_reverse_nodes()

print(f"{g.sanity=}")  # True
print(f"{g.graph=}")  # {'D': ['A', 'E'], 'E': ['A'], 'A': ['C'], 'C': ['F', 'G'], 'F': ['B'], 'B': ['C'], 'G': []}

print('bfs (breadth first search)')
g.bfs('D', lambda x: print(x, end=' '))  # D A E C F G B
print()
print('dfs (depth first search)')
g.dfs('D', lambda x: print(x, end=' '))  # D A C F B G E
print()
print(f"{g.is_cyclic=}")  # True, because C > F > B > C is cyclic in a directed graph
print(f"{g.bfs_shortest_path('D', 'G')=}")  # ['D', 'A', 'C', 'G']
print(f"{g.dijkstra('D')=}")      # {'D': 0, 'E': 3, 'A': 2, 'C': 5, 'F': 7, 'B': 9, 'G': 8}
print(f"{g.bellman_ford('D')=}")  # {'D': 0, 'E': 3, 'A': 2, 'C': 5, 'F': 7, 'B': 9, 'G': 8}

