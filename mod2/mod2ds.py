from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Callable, Iterable, Optional


@dataclass(order=True)
class Record:
    numeric_key: int
    alpha_data: str
    alnum_validation: str


# ---------------------------
# Array-based implementations
# ---------------------------
def insertion_sort_array(records: list[Record], key: Callable[[Record], object]) -> None:
    for i in range(1, len(records)):
        current = records[i]
        j = i - 1
        while j >= 0 and key(records[j]) > key(current):
            records[j + 1] = records[j]
            j -= 1
        records[j + 1] = current


def binary_search_array(
    records: list[Record], target: object, key: Callable[[Record], object]
) -> int:
    left, right = 0, len(records) - 1
    while left <= right:
        mid = (left + right) // 2
        mid_value = key(records[mid])
        if mid_value == target:
            return mid
        if mid_value < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1


# --------------------------------
# Linked-list-based implementations
# --------------------------------
class LinkedListNode:
    def __init__(self, value: Record) -> None:
        self.value = value
        self.next: Optional[LinkedListNode] = None


class LinkedList:
    def __init__(self) -> None:
        self.head: Optional[LinkedListNode] = None

    def append(self, value: Record) -> None:
        new_node = LinkedListNode(value)
        if self.head is None:
            self.head = new_node
            return

        cur = self.head
        while cur.next is not None:
            cur = cur.next
        cur.next = new_node

    def insertion_sort(self, key: Callable[[Record], object]) -> None:
        sorted_head: Optional[LinkedListNode] = None
        current = self.head

        while current is not None:
            next_node = current.next
            sorted_head = self._insert_sorted(sorted_head, current, key)
            current = next_node

        self.head = sorted_head

    @staticmethod
    def _insert_sorted(
        sorted_head: Optional[LinkedListNode],
        node: LinkedListNode,
        key: Callable[[Record], object],
    ) -> LinkedListNode:
        node.next = None
        if sorted_head is None or key(node.value) < key(sorted_head.value):
            node.next = sorted_head
            return node

        cur = sorted_head
        while cur.next is not None and key(cur.next.value) <= key(node.value):
            cur = cur.next

        node.next = cur.next
        cur.next = node
        return sorted_head

    def binary_search(self, target: object, key: Callable[[Record], object]) -> int:
        # Linked lists do not support O(log n) random access. This implementation
        # still works functionally but is O(n log n) due to repeated traversal.
        length = self._length()
        left, right = 0, length - 1

        while left <= right:
            mid = (left + right) // 2
            mid_node = self._node_at(mid)
            if mid_node is None:
                return -1

            mid_value = key(mid_node.value)
            if mid_value == target:
                return mid
            if mid_value < target:
                left = mid + 1
            else:
                right = mid - 1
        return -1

    def _node_at(self, index: int) -> Optional[LinkedListNode]:
        cur = self.head
        for _ in range(index):
            if cur is None:
                return None
            cur = cur.next
        return cur

    def _length(self) -> int:
        size = 0
        cur = self.head
        while cur is not None:
            size += 1
            cur = cur.next
        return size


# --------------------------
# Binary Search Tree (BST)
# --------------------------
class BSTNode:
    def __init__(self, value: Record) -> None:
        self.value = value
        self.left: Optional[BSTNode] = None
        self.right: Optional[BSTNode] = None


class BinarySearchTree:
    def __init__(self, key: Callable[[Record], object]) -> None:
        self.root: Optional[BSTNode] = None
        self.key = key

    def insert(self, value: Record) -> None:
        if self.root is None:
            self.root = BSTNode(value)
            return

        cur = self.root
        while True:
            if self.key(value) < self.key(cur.value):
                if cur.left is None:
                    cur.left = BSTNode(value)
                    return
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = BSTNode(value)
                    return
                cur = cur.right

    def search(self, target: object) -> Optional[Record]:
        cur = self.root
        while cur is not None:
            cur_value = self.key(cur.value)
            if cur_value == target:
                return cur.value
            cur = cur.right if target > cur_value else cur.left
        return None

    def inorder(self) -> list[Record]:
        result: list[Record] = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, node: Optional[BSTNode], out: list[Record]) -> None:
        if node is None:
            return
        self._inorder_recursive(node.left, out)
        out.append(node.value)
        self._inorder_recursive(node.right, out)


def build_linked_list(records: Iterable[Record]) -> LinkedList:
    ll = LinkedList()
    for record in records:
        ll.append(record)
    return ll


def benchmark(records: list[Record], dataset_name: str, sort_field: str) -> None:
    if not records:
        print(f"\n=== {dataset_name} | {sort_field} ===")
        print("No records found.")
        return

    if sort_field == "numeric_key":
        key_fn = lambda r: r.numeric_key
        target = records[len(records) // 2].numeric_key
    elif sort_field == "alpha_data":
        key_fn = lambda r: r.alpha_data
        target = records[len(records) // 2].alpha_data
    else:
        raise ValueError(f"Unsupported sort_field: {sort_field}")

    # Array benchmark
    arr = records.copy()
    t0 = perf_counter()
    insertion_sort_array(arr, key_fn)
    sort_time_array = perf_counter() - t0
    t0 = perf_counter()
    idx = binary_search_array(arr, target, key_fn)
    search_time_array = perf_counter() - t0

    # Linked list benchmark
    ll = build_linked_list(records)
    t0 = perf_counter()
    ll.insertion_sort(key_fn)
    sort_time_ll = perf_counter() - t0
    t0 = perf_counter()
    ll_idx = ll.binary_search(target, key_fn)
    search_time_ll = perf_counter() - t0

    # BST benchmark
    bst = BinarySearchTree(key_fn)
    t0 = perf_counter()
    for rec in records:
        bst.insert(rec)
    build_time_bst = perf_counter() - t0
    t0 = perf_counter()
    found = bst.search(target)
    search_time_bst = perf_counter() - t0

    print(f"\n=== {dataset_name} | sort/search by {sort_field} ===")
    print(
        f"Array       -> insertion_sort: {sort_time_array:.6f}s, "
        f"binary_search: {search_time_array:.6f}s, found_index: {idx}"
    )
    print(
        f"Linked List -> insertion_sort: {sort_time_ll:.6f}s, "
        f"binary_search: {search_time_ll:.6f}s, found_index: {ll_idx}"
    )
    print(
        f"BST         -> build(tree): {build_time_bst:.6f}s, "
        f"search: {search_time_bst:.6f}s, found: {found is not None}"
    )


def load_records(csv_path: Path) -> list[Record]:
    records: list[Record] = []
    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file, delimiter="|")
        for row in reader:
            records.append(
                Record(
                    numeric_key=int(row["key"]),
                    alpha_data=row["data"],
                    alnum_validation=row["validation"],
                )
            )
    return records


def main() -> None:
    data_dir = Path(__file__).resolve().parent / "Module Two Data Structures Data Sets"
    datasets = sorted(data_dir.glob("*.csv"))

    if not datasets:
        print(f"No CSV files found in {data_dir}")
        return

    print(f"Using {len(datasets)} datasets from: {data_dir}")
    for dataset_path in datasets:
        records = load_records(dataset_path)
        benchmark(records, dataset_path.name, "numeric_key")
        benchmark(records, dataset_path.name, "alpha_data")


if __name__ == "__main__":
    main()
