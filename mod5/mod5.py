import csv
import hashlib
import math
import os
import time
from collections import defaultdict


def process_data(directory):
    files = [
        os.path.join(directory, f) for f in os.listdir(directory) if f.endswith(".csv")
    ]

    # Challenge 1: Welford's algorithm for Standard Deviation
    count = 0
    mean = 0.0
    m2 = 0.0

    # Challenge 2: Word frequency tracking (Inverted Index structure)
    word_counts = defaultdict(int)

    # Challenge 3: Validation tracker
    valid_count = 0
    invalid_count = 0

    # Challenge 4: Partitioning by value (Bucketing) and data contents (Inverted Index for record indices)
    # Since we can't keep 300k full records in memory efficiently for a small proof of concept,
    # we'll store just the record indices in our partitions.
    value_partitions = defaultdict(list)
    word_index = defaultdict(list)
    bucket_size = 100000  # Partition range size for values

    start_time = time.time()

    for file in files:
        with open(file, "r", encoding="utf-8") as f:
            reader = csv.reader(f, delimiter="|")
            header = next(reader)

            for row in reader:
                if len(row) != 6:
                    continue

                idx, val_str, clen, ws, data, validation = row

                try:
                    val = int(val_str)
                except ValueError:
                    continue

                # Challenge 1: Update Welford's stats
                count += 1
                delta = val - mean
                mean += delta / count
                delta2 = val - mean
                m2 += delta * delta2

                # Challenge 2 & 4 (Data Partitioning): Word counts and Index
                words = data.split()
                for word in words:
                    word_counts[word] += 1
                    # In a real scenario, we might just store a reference to the file and line number,
                    # but here we'll store the record `idx`.
                    # To save memory in this PoC, we only track the first 10 occurrences per word.
                    if len(word_index[word]) < 10:
                        word_index[word].append(idx)

                # Challenge 3: Validate Checksum
                # The checksum is a SHA-256 of the pipe-delimited string of the first 5 fields
                raw_string = f"{idx}|{val_str}|{clen}|{ws}|{data}"
                checksum = hashlib.sha256(raw_string.encode("utf-8")).hexdigest()
                if checksum == validation:
                    valid_count += 1
                else:
                    invalid_count += 1

                # Challenge 4: Partition by Value
                bucket = val // bucket_size
                # To save memory, only keep up to 10 indices per bucket
                if len(value_partitions[bucket]) < 10:
                    value_partitions[bucket].append(idx)

    end_time = time.time()

    # Finalize Standard Deviation
    variance = m2 / (count - 1) if count > 1 else 0
    std_dev = math.sqrt(variance)

    print(f"--- Processing complete in {end_time - start_time:.2f} seconds ---")
    print(f"Total Records Processed: {count}")
    print(f"Standard Deviation of Value: {std_dev:.2f}")
    print(f"Valid Checksums: {valid_count}, Invalid: {invalid_count}")
    print(f"Unique Words Found: {len(word_counts)}")
    print(f"Number of Value Partitions Created: {len(value_partitions)}")

    # Show a sample word query
    sample_word = "coachability"
    print(f"Query for word '{sample_word}':")
    print(f"  Count: {word_counts[sample_word]}")
    print(f"  Sample Record Indices: {word_index[sample_word]}")


if __name__ == "__main__":
    project_dir = "Project Data Sets"
    process_data(project_dir)
