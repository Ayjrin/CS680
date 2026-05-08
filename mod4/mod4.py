import csv
import os
import random
import sys
import time

all_durations = []


class Record:
    """
    represents a single data record from the csv file.
    """

    def __init__(self, sequence, data):
        self.key = int(sequence)
        self.sequence = sequence
        self.data = data

    def __repr__(self):
        return f"Record(sequence={self.sequence}, data='{self.data}')"


class Node:
    def __init__(self, record):
        self.record = record
        self.key = record.key
        self.left = None
        self.right = None
        self.height = 1


class AVLTree:
    def __init__(self):
        self.root = None

    def _get_height(self, node):
        if not node:
            return 0
        return node.height

    def _update_height(self, node):
        node.height = 1 + max(self._get_height(node.left), self._get_height(node.right))

    def _right_rotate(self, y):
        x = y.left
        T2 = x.right

        # Rotate
        x.right = y
        y.left = T2

        # Update heights
        self._update_height(y)
        self._update_height(x)

        # Return new root
        return x

    def _left_rotate(self, x):
        y = x.right
        T2 = y.left

        # Rotate
        y.left = x
        x.right = T2

        # Update heights
        self._update_height(x)
        self._update_height(y)

        # Return new root
        return y

    def _get_balance(self, node):
        if not node:
            return 0
        return self._get_height(node.left) - self._get_height(node.right)

    def _rebalance(self, node, record_key):
        balance = self._get_balance(node)

        # Left Left
        if balance > 1 and record_key < node.left.key:
            return self._right_rotate(node)

        # Right Right
        if balance < -1 and record_key > node.right.key:
            return self._left_rotate(node)

        # Left Right
        if balance > 1 and record_key > node.left.key:
            node.left = self._left_rotate(node.left)
            return self._right_rotate(node)

        # Right Left
        if balance < -1 and record_key < node.right.key:
            node.right = self._right_rotate(node.right)
            return self._left_rotate(node)

        return node

    def insert(self, record):
        """Public method to insert a record into the tree."""
        self.root = self._insert(self.root, record)

    def _insert(self, node, record):
        if not node:
            return Node(record)

        if record.key < node.key:
            node.left = self._insert(node.left, record)
        elif record.key > node.key:
            node.right = self._insert(node.right, record)
        else:
            return node

        # Update height of ancestor node
        self._update_height(node)

        # Rebalance the node if necessary
        return self._rebalance(node, record.key)

    def preorder(self):
        """Public method to print preorder traversal of the tree."""
        self._preorder(self.root)
        print()  # Print a newline at the end

    def _preorder(self, node):
        if node:
            print(f"{node.key} ", end="")
            self._preorder(node.left)
            self._preorder(node.right)

    def verify_avl(self):
        """Validates if the tree is a valid AVL tree."""

        def check(node, min_key=float("-inf"), max_key=float("inf")):
            if not node:
                return True, 0

            # Check BST property
            if not (min_key < node.key < max_key):
                return False, 0

            left_is_avl, left_height = check(node.left, min_key, node.key)
            if not left_is_avl:
                return False, 0

            right_is_avl, right_height = check(node.right, node.key, max_key)
            if not right_is_avl:
                return False, 0

            # Check balance factor
            balance = left_height - right_height
            if abs(balance) > 1:
                return False, 0

            return True, 1 + max(left_height, right_height)

        is_valid, _ = check(self.root)

        if is_valid:
            print("Tree Verification SUCCESS\n")
        else:
            print("Tree Verification FAILED\n")

    def binary_search(self, target_sequence, target_word):
        """
        Searches the AVL tree for a specific sequence number and validates the word.
        Returns a tuple: (Found Record or None, Number of nodes visited)
        """
        return self._search(self.root, int(target_sequence), target_word, 0)

    def _search(self, node, target_key, target_word, nodes_visited):
        if not node:
            print(f"  -> FAILED: Record not found.")
            print(f"  -> Nodes accessed during search: {nodes_visited}")
            return None, nodes_visited

        nodes_visited += 1

        if target_key == node.key:
            # We found the key, now let's check if the word matches
            if node.record.data == target_word:
                print(f"  -> SUCCESS: Record found!")
                print(f"  -> Nodes accessed during search: {nodes_visited}\n")
                return node.record, nodes_visited
            else:
                # Key matches, but data doesn't.
                print(f"  -> FAILED: Record not found.")
                print(f"  -> Nodes accessed during search: {nodes_visited}\n")
                return None, nodes_visited
        elif target_key < node.key:
            return self._search(node.left, target_key, target_word, nodes_visited)
        else:
            return self._search(node.right, target_key, target_word, nodes_visited)


def load_data(file_path):
    records = []
    print(f"Loading data from {file_path}...")
    try:
        with open(file_path, mode="r", encoding="utf-8") as csvfile:
            # the file is pipe-separated
            reader = csv.DictReader(csvfile, delimiter="|")
            for row in reader:
                # basic validation to ensure row isn't empty or malformed
                if row.get("sequence"):
                    records.append(Record(row["sequence"], row["data"]))
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return []
    except Exception as e:
        print(f"An error occurred while loading data: {e}")
        return []

    print(f"Loaded {len(records)} records.")
    return records


def build_avl_tree(arr, file_path):
    print(f"Data loaded from {file_path}. Building AVL Tree.")
    start_time = time.time()

    tree = AVLTree()
    for record in arr:
        tree.insert(record)

    end_time = time.time()
    print(f"AVL Tree built in {end_time - start_time:.4f} seconds.")
    all_durations.append(end_time - start_time)
    return tree


# process file helper
def process_file(file_path):
    records = load_data(file_path)

    if not records:
        print(f"No records found in {file_path}.")
        return []
    return records


def main():
    path = "ModuleFourActivityDataSets"

    # define directory and ask if it doesnt exist
    if not os.path.exists(path):
        path = "Module Four Activity Data Sets"
        if not os.path.exists(path):
            path = input("What is the right path name? ")

    # loop through the files
    for i in range(1, 6):
        file_name = f"Module 4-1 Data Set-{i}.csv"
        file_path = os.path.join(path, file_name)

        if os.path.exists(file_path):
            print(f"\n{'=' * 50}")
            print(f"Processing File {i}: {file_name}")
            print(f"{'=' * 50}")

            records = process_file(file_path)

            if records:
                tree = build_avl_tree(records, file_path)
                tree.verify_avl()

                # --- Part 2: Search Algorithm Demonstration ---
                # pick a random record from loaded records to search for
                for _ in range(5):
                    target_record = records[random.randint(0, len(records))]
                    print(
                        f"Searching for Sequence: {target_record.sequence}, Word: '{target_record.data}'..."
                    )
                    tree.binary_search(target_record.sequence, target_record.data)

        else:
            print(f"\nFile name error on {file_name}")

    if all_durations:
        average_time = 0
        for duration in all_durations:
            average_time += duration
        average_time /= len(all_durations)
        print(f"Average tree build time: {average_time:.4f} seconds")


if __name__ == "__main__":
    main()
