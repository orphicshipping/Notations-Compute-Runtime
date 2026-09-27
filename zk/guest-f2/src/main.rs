//! Candidate F2 checker guest, preserving ste.sp1.kernel-io.v1 public values.
//! Unregistered until an independently rebuilt ELF and native proof gates pass.
#![no_main]
use execution_commitment::commit;
use execution_model::{INPUT_TAG, OUTPUT_TAG};
sp1_zkvm::entrypoint!(main);
pub fn main() {
    let input = sp1_zkvm::io::read_vec();
    let input_identity = commit(INPUT_TAG, &[&input]);
    sp1_zkvm::io::commit_slice(b"ste.sp1.kernel-io.v1");
    sp1_zkvm::io::commit_slice(input_identity.as_bytes());
    match execution_f2_checker::check(&input) {
        Ok(output) => {
            sp1_zkvm::io::commit_slice(&[0]);
            sp1_zkvm::io::commit_slice(commit(OUTPUT_TAG, &[&output]).as_bytes());
            sp1_zkvm::io::commit_slice(&0u32.to_le_bytes());
        }
        Err(fault) => {
            sp1_zkvm::io::commit_slice(&[1]);
            sp1_zkvm::io::commit_slice(&(fault as u32).to_le_bytes());
        }
    }
}
