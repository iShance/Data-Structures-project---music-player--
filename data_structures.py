class SongNode:
    def __init__(self, title: str):
        self.title = title
        self.prev = None
        self.next = None


class DoublyLinkedPlaylist:
    """Doubly linked list to represent the playlist.

    Keeps a pointer to the current song to support next/previous navigation.
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None

    def add_song(self, title: str):
        new_node = SongNode(title)
        if self.head is None:
            self.head = self.tail = self.current = new_node
        else:
            self.tail.next = new_node
            new_node.prev = self.tail
            self.tail = new_node
        return new_node

    def remove_current(self):
        if self.current is None:
            return None

        node_to_remove = self.current

        # Update links
        if node_to_remove.prev:
            node_to_remove.prev.next = node_to_remove.next
        else:
            self.head = node_to_remove.next

        if node_to_remove.next:
            node_to_remove.next.prev = node_to_remove.prev
        else:
            self.tail = node_to_remove.prev

        # Move current pointer
        if node_to_remove.next:
            self.current = node_to_remove.next
        else:
            self.current = node_to_remove.prev

        node_to_remove.prev = node_to_remove.next = None
        return node_to_remove

    def move_next(self):
        if self.current and self.current.next:
            self.current = self.current.next
        return self.current

    def move_prev(self):
        if self.current and self.current.prev:
            self.current = self.current.prev
        return self.current

    def set_current_by_index(self, index: int):
        node = self.head
        i = 0
        while node is not None and i < index:
            node = node.next
            i += 1
        self.current = node
        return node

    def get_index_of_current(self) -> int:
        node = self.head
        index = 0
        while node is not None:
            if node is self.current:
                return index
            node = node.next
            index += 1
        return -1

    def get_all_titles(self):
        titles = []
        node = self.head
        while node is not None:
            titles.append(node.title)
            node = node.next
        return titles

    def clear(self):
        self.head = self.tail = self.current = None


class Stack:
    """Simple stack used for playback history."""

    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            return None
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self):
        return len(self._items) == 0

    def to_list(self):
        # Return a copy from newest to oldest
        return list(reversed(self._items))


class Queue:
    """Simple queue used for upcoming songs."""

    def __init__(self):
        self._items = []

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        if self.is_empty():
            return None
        return self._items.pop(0)

    def is_empty(self):
        return len(self._items) == 0

    def to_list(self):
        return list(self._items)
