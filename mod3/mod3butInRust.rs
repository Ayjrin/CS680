use std::fs::File;
use std::io::{self, BufRead};
use std::path::Path;
use std::time::Instant;

// define the data structure
#[derive(Debug, Clone)]
struct Record {
    key: i64,
    _data_a: String,
    _data_b: String,
    _validation: String,
}

impl Record {
    fn new(key: i64, data_a: String, data_b: String, validation: String) -> Self {
        Record {
            key,
            _data_a: data_a,
            _data_b: data_b,
            _validation: validation,
        }
    }
}

fn load_data(file_path: &str) -> Vec<Record> {
    let mut records = Vec::new();
    println!("Loading data from {}...", file_path);

    let path = Path::new(file_path);
    let file = match File::open(&path) {
        Ok(file) => file,
        Err(e) => {
            println!("Error: File not found at {}: {}", file_path, e);
            return records;
        }
    };

    let reader = io::BufReader::new(file);

    for (index, line) in reader.lines().enumerate() {
        if let Ok(line_content) = line {
            // skip header or empty lines
            if index == 0 && line_content.starts_with("key|") {
                continue;
            }
            if line_content.trim().is_empty() {
                continue;
            }

            let parts: Vec<&str> = line_content.split('|').collect();
            if parts.len() >= 4 {
                if let Ok(key) = parts[0].parse::<i64>() {
                    records.push(Record::new(
                        key,
                        parts[1].to_string(),
                        parts[2].to_string(),
                        parts[3].to_string(),
                    ));
                }
            }
        }
    }

    println!("Loaded {} records.", records.len());
    records
}

fn heapify(arr: &mut [Record], n: usize, i: usize) {
    let mut largest = i; // initialize largest as root
    let l = 2 * i + 1; // left = 2*i + 1
    let r = 2 * i + 2; // right = 2*i + 2

    // see if left child of root exists and is greater than root
    if l < n && arr[l].key > arr[largest].key {
        largest = l;
    }

    // see if right child of root exists and is greater than root
    if r < n && arr[r].key > arr[largest].key {
        largest = r;
    }

    // change root, if needed
    if largest != i {
        arr.swap(i, largest); // swap

        // heapify the root.
        heapify(arr, n, largest);
    }
}

fn heap_sort(arr: &mut [Record]) {
    let n = arr.len();

    // build a maxheap.
    println!("Building max heap...");
    // start from the last non-leaf node and go up to the root
    for i in (0..n / 2).rev() {
        heapify(arr, n, i);
    }

    // one by one extract elements
    println!("Sorting...");
    for i in (1..n).rev() {
        // move current root to end
        arr.swap(0, i);
        // call max heapify on the reduced heap
        heapify(arr, i, 0);
    }
}

// process file helper
fn process_file(file_path: &str) -> Option<f64> {
    // returning duration instead of using global list to avoid unsafe rust.
    let mut records = load_data(file_path);

    if records.is_empty() {
        println!("No records found in {}.", file_path);
        return None;
    }

    println!("Data loaded from {}. Starting Heap Sort.", file_path);
    let start_time = Instant::now();

    heap_sort(&mut records);

    let duration = start_time.elapsed();
    let duration_secs = duration.as_secs_f64();
    println!("Heap Sort completed in {:.4} seconds.", duration_secs);

    // validation
    println!("Verifying sort order...");
    let mut is_sorted = true;
    for i in 0..records.len() - 1 {
        if records[i].key > records[i + 1].key {
            is_sorted = false;
            println!(
                "Sort failed at index {}: {} > {}",
                i,
                records[i].key,
                records[i + 1].key
            );
            break;
        }
    }

    if is_sorted {
        println!("Sort SUCCESS");
    } else {
        println!("Sort FAILED");
    }

    Some(duration_secs)
}

fn main() {
    let mut all_durations = Vec::new();

    // define the base directory containing the datasets
    let mut base_path = "ModuleThreeActivityDataSets";

    // fallback to absolute path
    if !Path::new(base_path).exists() {
        base_path = "/home/ayjrin/Desktop/School/CS680/CS680/ModuleThreeActivityDataSets";
    }

    if !Path::new(base_path).exists() {
        println!("Directory {} does not exist.", base_path);
        return;
    }

    // loop through the files
    for i in 1..=6 {
        let file_name = format!("Module 3-1 Activity Data Set-{}.csv", i);
        let file_path = Path::new(base_path).join(&file_name);

        if file_path.exists() {
            println!("\n{}", "=".repeat(50));
            println!("Processing File {}: {}", i, file_name);
            println!("{}", "=".repeat(50));
            if let Some(duration) = process_file(file_path.to_str().unwrap()) {
                all_durations.push(duration);
            }
        } else {
            println!("File name error on {}", file_name)
        }
    }

    let mut average_time = 0.0;
    for duration in &all_durations {
        average_time += duration;
    }
    if !all_durations.is_empty() {
        average_time /= all_durations.len() as f64;
    }
    println!("Average sort time: {}", average_time);
}
