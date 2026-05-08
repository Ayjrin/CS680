import csv
import os
import sys
import time

all_durations = []


# define the data structure
class Record:
    """
    represents a single data record from the csv file.
    """

    def __init__(self, key, data_a, data_b, validation):
        self.key = int(key)
        self.data_a = data_a
        self.data_b = data_b
        self.validation = validation

    def __repr__(self):
        return f"Record(key={self.key}, data_a='{self.data_a}', data_b='{self.data_b}', validation='{self.validation}')"


def load_data(file_path):
    records = []
    print(f"Loading data from {file_path}...")
    try:
        with open(file_path, mode="r", encoding="utf-8") as csvfile:
            # the file is pipe-separated
            reader = csv.DictReader(csvfile, delimiter="|")
            for row in reader:
                # basic validation to ensure row isn't empty or malformed
                if row["key"]:
                    records.append(
                        Record(
                            row["key"], row["data-a"], row["data-b"], row["validation"]
                        )
                    )
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return []
    except Exception as e:
        print(f"An error occurred while loading data: {e}")
        return []

    print(f"Loaded {len(records)} records.")
    return records


def heapify(arr, n, i):
    """
    to heapify a subtree rooted with node i which is an index in arr[].
    n is size of heap.
    """
    largest = i  # initialize largest as root
    l = 2 * i + 1  # left = 2*i + 1
    r = 2 * i + 2  # right = 2*i + 2

    # see if left child of root exists and is greater than root
    if l < n and arr[l].key > arr[largest].key:
        largest = l

    # see if right child of root exists and is greater than root
    if r < n and arr[r].key > arr[largest].key:
        largest = r

    # change root, if needed
    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]  # swap

        # heapify the root.
        heapify(arr, n, largest)


def heap_sort(arr):
    n = len(arr)

    # build a maxheap.
    print("Building max heap...")
    # start from the last non-leaf node and go up to the root
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)

    # one by one extract elements
    print("Sorting...")
    for i in range(n - 1, 0, -1):
        # move current root to end
        arr[i], arr[0] = arr[0], arr[i]
        # call max heapify on the reduced heap
        heapify(arr, i, 0)


# process file helper
def process_file(file_path):
    records = load_data(file_path)

    if not records:
        print(f"No records found in {file_path}.")
        return

    # to avoid hitting recursion limits on very large datasets with the recursive heapify
    # (though usually log(n) depth is fine, explicit limit setting is safe practice)
    sys.setrecursionlimit(max(2000, int(len(records) * 0.1)))

    print(f"Data loaded from {file_path}. Starting Heap Sort.")
    start_time = time.time()

    heap_sort(records)

    end_time = time.time()
    print(f"Heap Sort completed in {end_time - start_time:.4f} seconds.")
    all_durations.append(end_time - start_time)

    # validation
    print("Verifying sort order...")
    is_sorted = True
    for i in range(len(records) - 1):
        if records[i].key > records[i + 1].key:
            is_sorted = False
            print(f"Sort failed at index {i}: {records[i].key} > {records[i + 1].key}")
            break

    if is_sorted:
        print("Sort SUCCESS")
    else:
        print("Sort FAILED")


def main():
    # define the base directory containing the datasets
    base_path = "ModuleThreeActivityDataSets"

    # fallback to absolute path
    if not os.path.exists(base_path):
        base_path = (
            "/home/ayjrin/Desktop/School/CS680/CS680/ModuleThreeActivityDataSets"
        )

    if not os.path.exists(base_path):
        print(f"Wee Woo Wee Woo -- {base_path} does not exist.")
        return

    # loop through the filesa
    for i in range(1, 7):
        file_name = f"Module 3-1 Activity Data Set-{i}.csv"
        file_path = os.path.join(base_path, file_name)

        if os.path.exists(file_path):
            print(f"\n{'=' * 50}")
            print(f"Processing File {i}: {file_name}")
            print(f"{'=' * 50}")
            process_file(file_path)
        else:
            print(f"\nFile name error on {file_name}")
    average_time = 0
    for duration in all_durations:
        average_time += duration
    average_time /= len(all_durations)
    print(f"Average sort time: {average_time}")


if __name__ == "__main__":
    main()
