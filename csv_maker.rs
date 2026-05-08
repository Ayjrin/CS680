use std::fs::File;
use std::io::{BufWriter, Write};
use std::time::{SystemTime, UNIX_EPOCH};

// Simple Xorshift RNG for speed and no dependencies
struct Rng {
    state: u64,
}

impl Rng {
    fn new(seed: u64) -> Self {
        // Ensure seed is non-zero
        let state = if seed == 0 { 123456789 } else { seed };
        Self { state }
    }

    fn next_u64(&mut self) -> u64 {
        let mut x = self.state;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.state = x;
        x
    }

    // Range [min, max)
    fn range(&mut self, min: u64, max: u64) -> u64 {
        if min >= max {
            return min;
        }
        min + (self.next_u64() % (max - min))
    }
}

fn random_string(rng: &mut Rng, min_len: usize, max_len: usize) -> String {
    let len = rng.range(min_len as u64, max_len as u64 + 1) as usize;
    let chars = b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
    let mut s = String::with_capacity(len);
    for _ in 0..len {
        let idx = rng.range(0, chars.len() as u64) as usize;
        s.push(chars[idx] as char);
    }
    s
}

fn random_hex(rng: &mut Rng, len: usize) -> String {
    let chars = b"0123456789abcdef";
    let mut s = String::with_capacity(len);
    for _ in 0..len {
        let idx = rng.range(0, chars.len() as u64) as usize;
        s.push(chars[idx] as char);
    }
    s
}

fn main() -> std::io::Result<()> {
    // Seed with current time
    let start_time = SystemTime::now();
    let seed = start_time.duration_since(UNIX_EPOCH).unwrap().as_nanos() as u64;
    let mut rng = Rng::new(seed);

    // Target file path
    let dir_path = "/home/ayjrin/Desktop/School/CS680/CS680/ModuleThreeActivityDataSets";
    let file_name = "Module  3-1 Activity Data Set-6.csv";
    let file_path = format!("{}/{}", dir_path, file_name);

    println!("Creating file: {}", file_path);

    let file = File::create(&file_path)?;
    let mut writer = BufWriter::with_capacity(1024 * 1024, file); // 1MB buffer

    // Write Header
    writeln!(writer, "key|data-a|data-b|validation")?;

    let count = 10_000_000;

    for i in 0..count {
        if i % 1_000_000 == 0 && i > 0 {
            println!("Generated {} records...", i);
        }

        // Generate data fields
        // key: 9 digits
        let key = rng.range(100_000_000, 999_999_999);
        // data-a, data-b: random alphanumeric strings
        let data_a = random_string(&mut rng, 5, 15);
        let data_b = random_string(&mut rng, 5, 15);
        // validation: 64 char hex string
        let validation = random_hex(&mut rng, 64);

        writeln!(writer, "{}|{}|{}|{}", key, data_a, data_b, validation)?;
    }

    writer.flush()?;

    let elapsed = start_time.elapsed().unwrap().as_secs_f64();
    println!(
        "Done! Generated {} records in {:.2} seconds.",
        count, elapsed
    );

    Ok(())
}
