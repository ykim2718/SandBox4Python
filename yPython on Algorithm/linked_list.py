"""
y, 2022.5.11
linked_list.py
https://realpython.com/linked-lists-python/
"""


class LinkedListNode:
    def __init__(self, data):
        self.data = data
        self.next = None

    def __repr__(self):
        return self.data


class LinkedList:
    def __init__(self, a=[]):
        self.head = None
        try:
            for x in a:
                self.add_last(x)
        except TypeError:
            pass

    def __repr__(self):
        node = self.head
        nodes = []
        while node is not None:
            nodes.append(node.data)
            node = node.next
        nodes.append("None")
        return " -> ".join(nodes)

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node
            node = node.next

    def add_first(self, data) -> bool:
        node = LinkedListNode(data)
        node.next = self.head
        self.head = node
        return True

    def add_last(self, data) -> bool:
        node = LinkedListNode(data)
        if self.head is None:
            self.head = node
        else:
            for tail in self:
                pass
            tail.next = node
        return True

    def add_after(self, target_node_data, new_node_data) -> bool:
        if self.head is None:
            return False
        for node in self:
            if node.data == target_node_data:
                new_node = LinkedListNode(new_node_data)
                new_node.next = node.next
                node.next = new_node
                return True
        return False

    def add_before(self, target_node_data, new_node_data) -> bool:
        if self.head is None:
            return False
        if self.head.data == target_node_data:
            return self.add_first(new_node_data)
        prev_node = self.head
        for node in self:
            if node.data == target_node_data:
                new_node = LinkedListNode(new_node_data)
                prev_node.next = new_node
                new_node.next = node
                return True
            prev_node = node
        return False

    def remove(self, target_node_data) -> bool:
        if self.head is None:
            return False
        if self.head.data == target_node_data:
            self.head = self.head.next
            return True
        previous_node = self.head
        for node in self:
            if node.data == target_node_data:
                previous_node.next = node.next
                return True
            previous_node = node
        return False


if __name__ == '__main__':

    a = LinkedList()
    a.add_first('A')
    a.add_last('C')
    a.add_after('A', 'a')
    a.add_after('C', 'c')
    a.add_before('C', 'b')
    print(a)

    a.remove('A')
    a.remove('C')
    print(a)

    a = LinkedList(list('abcde'))
    print(a)
