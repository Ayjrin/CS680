import csv
import sys
import os
from pathlib import Path
from time import perf_counter
from concurrent.futures import ProcessPoolExecutor, as_completed


def load_csv_data(csv_path: Path) -> list[str]:
    words = []
    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file, delimiter="|")
        for row in reader:
            words.append(row["data"])
    return words

def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key

def merge_sort(arr, left, right):
    if left < right:
        mid = (left + right) // 2
        merge_sort(arr, left, mid)
        merge_sort(arr, mid + 1, right)
        merge(arr, left, mid, right)

def merge(arr, left, mid, right):
    n1 = mid - left + 1
    n2 = right - mid
    L = [0] * n1
    R = [0] * n2
    for i in range(n1): L[i] = arr[left + i]
    for j in range(n2): R[j] = arr[mid + 1 + j]
    i = 0; j = 0; k = left
    while i < n1 and j < n2:
        if L[i] <= R[j]:
            arr[k] = L[i]; i += 1
        else:
            arr[k] = R[j]; j += 1
        k += 1
    while i < n1:
        arr[k] = L[i]; i += 1; k += 1
    while j < n2:
        arr[k] = R[j]; j += 1; k += 1

def partition(arr, low, high):
    pivot = arr[high]
    i = low - 1
    for j in range(low, high):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1

def quick_sort(arr, low, high):
    if low < high:
        p = partition(arr, low, high)
        quick_sort(arr, low, p - 1)
        quick_sort(arr, p + 1, high)


def sort_with_all_algorithms(dataset: list[str], set_count: int) -> str:
    # Prepare the output string buffer
    output_buffer = []
    output_buffer.append(f"\nWorking on set {set_count}")
    output_buffer.append(f"{'algorithm':<20} time in seconds")
    
    sorted_dataset = sorted(dataset)
    
    # Insertion Sort 
    data = dataset.copy()
    start = perf_counter()
    insertion_sort(data)
    elapsed = perf_counter() - start
    is_correct = data == sorted_dataset
    output_buffer.append(f"{'insertion_sort':<20} {elapsed:.6f} Correct: {is_correct}")


    # Merge Sort
    data = dataset.copy()
    start = perf_counter()
    merge_sort(data, 0, len(data) - 1)
    elapsed = perf_counter() - start
    is_correct = data == sorted_dataset
    output_buffer.append(f"{'merge_sort':<20} {elapsed:.6f} Correct: {is_correct}")

    # Quick Sort
    data = dataset.copy()
    sys.setrecursionlimit(max(2000, len(data) * 2)) # Fix for recursion depth 
    start = perf_counter()
    quick_sort(data, 0, len(data) - 1)
    elapsed = perf_counter() - start
    is_correct = data == sorted_dataset
    output_buffer.append(f"{'quick_sort':<20} {elapsed:.6f} Correct: {is_correct}")
    
    output_buffer.append("-" * 40)
    return "\n".join(output_buffer)

def process_file_wrapper(args):
    # unpack the tuple argument
    file_path, count = args
    data = load_csv_data(file_path)
    return sort_with_all_algorithms(data, count)


def main() -> None:
    data_dir = Path(__file__).resolve().parent / "Module Two Comparing Algorithms Data Sets"
    
    tasks = []
    for i in range(5):
        count = i + 1
        path = data_dir / f"Module 2-1 Data Set-{count}.csv"
        #  pass tuples: (path, count) so the worker knows which set it is
        tasks.append((path, count))

    print(f"Starting parallel processing on {len(tasks)} sets...\n")

    with ProcessPoolExecutor(max_workers=5) as executor:
        # 1. Submit all tasks (They start running immediately in background)
        futures = [executor.submit(process_file_wrapper, task) for task in tasks]
        
        # 2. Iterate through the list in order
        # wait for the next one of them to finish before printing result. It will still multiprocess. I think it will just be like an await.
        for future in futures:
            print(future.result())

if __name__ == "__main__":
    main()