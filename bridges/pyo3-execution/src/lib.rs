//! Optional Python bridge to existing deterministic Rust reference workloads.
//! The canonical Rust workspace and identities remain unchanged.

#[pyo3::pymodule]
mod scr_execution_bridge {
    use execution_core::reference::{
        encode_heat_input, encode_positions, HeatDiffusionKernel, PairwiseEnergyKernel,
        PAIRWISE_ENERGY_DESCRIPTOR,
    };
    use execution_core::DeterministicProgram;
    use pyo3::exceptions::PyValueError;
    use pyo3::prelude::*;

    #[pyfunction]
    fn pairwise_energy(positions: Vec<(i32, i32, i32)>) -> PyResult<i128> {
        let input = encode_positions(&positions);
        match PairwiseEnergyKernel.run(&input) {
            Ok(done) => {
                let bytes: [u8; 16] = done.output.try_into()
                    .map_err(|_| PyValueError::new_err("unexpected pairwise output length"))?;
                Ok(i128::from_le_bytes(bytes))
            }
            Err(fault) => Err(PyValueError::new_err(format!(
                "pairwise workload refused with code {}: {}", fault.exit_code, fault.detail
            ))),
        }
    }

    #[pyfunction]
    fn heat_diffusion(steps: u32, values: Vec<i64>) -> PyResult<Vec<i64>> {
        let input = encode_heat_input(steps, &values);
        match HeatDiffusionKernel.run(&input) {
            Ok(done) => {
                if done.output.len() % 8 != 0 {
                    return Err(PyValueError::new_err("unexpected heat output length"));
                }
                Ok(done.output.chunks_exact(8)
                    .map(|chunk| i64::from_le_bytes(chunk.try_into().unwrap()))
                    .collect())
            }
            Err(fault) => Err(PyValueError::new_err(format!(
                "heat workload refused with code {}: {}", fault.exit_code, fault.detail
            ))),
        }
    }

    #[pyfunction]
    fn pairwise_descriptor() -> PyResult<String> {
        String::from_utf8(PAIRWISE_ENERGY_DESCRIPTOR.to_vec())
            .map_err(|_| PyValueError::new_err("descriptor is not UTF-8"))
    }
}
