import os
import sys
import time


def compute_lps_array(pattern):
    length = 0
    lps = [0] * len(pattern)
    i = 1
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    return lps


def kmp_search(text, pattern):
    m = len(pattern)
    n = len(text)
    lps = compute_lps_array(pattern)
    i = 0
    j = 0
    matches = []

    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1

        if j == m:
            matches.append(i - j)
            j = lps[j - 1]
        elif i < n and pattern[j] != text[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    return matches


def search_dna_datasets(search_string, min_length=8):
    if len(search_string) < min_length:
        print(f"Error: Search string must be at least {min_length} characters long.")
        return

    data_dir = (
        "/home/ayjrin/Desktop/School/CS680/CS680/Module Four Short Paper Data Sets"
    )
    total_matches = 0
    start_time = time.time()

    print(f"Searching for '{search_string}' in all datasets...")

    for filename in sorted(os.listdir(data_dir)):
        if not filename.endswith(".csv"):
            continue

        filepath = os.path.join(data_dir, filename)
        file_matches = 0
        try:
            with open(filepath, "r") as f:
                header = f.readline()  # Skip header
                for line in f:
                    parts = line.strip().split("|")
                    if len(parts) == 2:
                        seq_num, dna = parts
                        matches = kmp_search(dna, search_string)
                        if matches:
                            file_matches += len(matches)
                            total_matches += len(matches)
            print(f"{filename}: {file_matches} matches found.")
        except Exception as e:
            print(f"Error reading {filename}: {e}")

    end_time = time.time()
    print(f"\nTotal matches found: {total_matches}")
    print(f"Search completed in {end_time - start_time:.4f} seconds.")


if __name__ == "__main__":
    test_sequence = "GTCACCCAGCGCG"
    search_dna_datasets(test_sequence)
