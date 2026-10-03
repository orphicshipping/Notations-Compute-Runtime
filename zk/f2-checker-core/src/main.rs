//! Bounded binary stdin/stdout adapter; errors never write a successful result.
use std::io::{self, Read, Write};
fn main() {
    let mut input = Vec::new();
    if io::stdin().take((execution_f2_checker::MAX_INPUT + 1) as u64).read_to_end(&mut input).is_err() {
        eprintln!("input read failed"); std::process::exit(2);
    }
    match execution_f2_checker::check(&input) {
        Ok(output) => { if io::stdout().write_all(&output).is_err() { std::process::exit(9); } }
        Err(fault) => { eprintln!("F2 checker refused: {fault:?}"); std::process::exit(fault as i32); }
    }
}
