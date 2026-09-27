//! Bounded ordinary simplicial homology over F2. Exact candidate checking only.
//! Wire profile: NSF2, version=1, field=2, ordinary=0, bounds=1; LE counts.
#![no_std]
#![forbid(unsafe_code)]
extern crate alloc;
use alloc::{vec, vec::Vec};

/// Maximum complete encoded request size (not a proving-capacity assertion).
pub const MAX_INPUT: usize = 2325;
/// Malformed encoding, bounds, canonical order, face, chain, candidate, policy.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Fault { Malformed = 2, Bounds = 3, Order = 4, Face = 5, Chain = 6, Candidate = 7, Policy = 8 }

type Bits = [u64; 4];
fn xor(a: &mut Bits, b: &Bits) { for i in 0..4 { a[i] ^= b[i]; } }
fn bit(a: &Bits, i: usize) -> bool { a[i / 64] & (1u64 << (i % 64)) != 0 }
fn rank(columns: &[Bits], rows: usize) -> usize {
    let mut pivots = vec![[0u64; 4]; rows];
    let mut count = 0;
    for original in columns {
        let mut column = *original;
        for i in (0..rows).rev() {
            if !bit(&column, i) { continue; }
            if pivots[i] == [0; 4] { pivots[i] = column; count += 1; break; }
            xor(&mut column, &pivots[i]);
        }
    }
    count
}
struct Reader<'a> { data: &'a [u8], at: usize }
impl Reader<'_> {
    fn byte(&mut self) -> Result<u8, Fault> {
        let v = *self.data.get(self.at).ok_or(Fault::Malformed)?; self.at += 1; Ok(v)
    }
    fn word(&mut self) -> Result<usize, Fault> {
        let lo = self.byte()?; let hi = self.byte()?; Ok(u16::from_le_bytes([lo, hi]) as usize)
    }
}

/// Accept precisely when the supplied vector equals ordinary F2 Betti numbers.
/// No face completion, sorting, implicit relabelling or floating-point arithmetic.
/// Output: b"NSF2O1", dimension-count u8; counts, ranks(D_k), Betti as u16 LE.
/// An error has no successful output and never becomes a zero-vector result.
pub fn check(input: &[u8]) -> Result<Vec<u8>, Fault> {
    if input.len() < 12 || input.len() > MAX_INPUT { return Err(Fault::Malformed); }
    if &input[..4] != b"NSF2" { return Err(Fault::Malformed); }
    if input[4..8] != [1, 2, 0, 1] { return Err(Fault::Policy); }
    let mut reader = Reader { data: input, at: 8 };
    let vertices = reader.word()?; let count = reader.word()?;
    if !(1..=64).contains(&vertices) || !(1..=256).contains(&count) { return Err(Fault::Bounds); }
    let mut groups: Vec<Vec<Vec<u16>>> = vec![vec![], vec![], vec![], vec![]];
    let mut previous: Option<Vec<u16>> = None;
    let mut dimension = 0;
    for _ in 0..count {
        let size = reader.byte()? as usize;
        if !(1..=4).contains(&size) { return Err(Fault::Bounds); }
        let mut simplex = Vec::with_capacity(size);
        for _ in 0..size {
            let v = reader.word()?;
            if v >= vertices { return Err(Fault::Bounds); }
            if simplex.last().is_some_and(|&p| p >= v as u16) { return Err(Fault::Order); }
            simplex.push(v as u16);
        }
        if let Some(ref p) = previous {
            if p.len() > size || (p.len() == size && *p >= simplex) { return Err(Fault::Order); }
        }
        dimension = size - 1;
        groups[dimension].push(simplex.clone()); previous = Some(simplex);
    }
    if groups[0].len() != vertices || groups[0].iter().enumerate().any(|(i, s)| s[0] != i as u16) {
        return Err(Fault::Face);
    }
    let length = reader.byte()? as usize;
    if length != dimension + 1 { return Err(Fault::Candidate); }
    let mut candidate = Vec::with_capacity(length);
    for _ in 0..length { candidate.push(reader.word()?); }
    if reader.at != input.len() { return Err(Fault::Malformed); }
    let mut boundaries: Vec<Vec<Bits>> = vec![vec![[0; 4]; vertices]];
    for k in 1..=dimension {
        let mut matrix = Vec::with_capacity(groups[k].len());
        for simplex in &groups[k] {
            let mut column = [0u64; 4];
            for omitted in 0..simplex.len() {
                let face: Vec<u16> = simplex.iter().enumerate().filter_map(|(i, &v)| (i != omitted).then_some(v)).collect();
                let row = groups[k - 1].binary_search(&face).map_err(|_| Fault::Face)?;
                column[row / 64] ^= 1u64 << (row % 64);
            }
            matrix.push(column);
        }
        boundaries.push(matrix);
    }
    for k in 2..=dimension {
        for column in &boundaries[k] {
            let mut composed = [0u64; 4];
            for (j, lower) in boundaries[k - 1].iter().enumerate() { if bit(column, j) { xor(&mut composed, lower); } }
            if composed != [0; 4] { return Err(Fault::Chain); }
        }
    }
    let mut ranks = vec![0usize; dimension + 2];
    for k in 1..=dimension { ranks[k] = rank(&boundaries[k], groups[k - 1].len()); }
    let counts: Vec<usize> = groups[..=dimension].iter().map(Vec::len).collect();
    let mut betti = Vec::with_capacity(length);
    for k in 0..length { betti.push(counts[k].checked_sub(ranks[k] + ranks[k + 1]).ok_or(Fault::Chain)?); }
    if candidate != betti { return Err(Fault::Candidate); }
    let mut output = b"NSF2O1".to_vec(); output.push(length as u8);
    for values in [&counts[..], &ranks[..length], &betti[..]] {
        for &v in values { output.extend_from_slice(&(v as u16).to_le_bytes()); }
    }
    Ok(output)
}

#[cfg(test)]
mod tests {
    use super::*;
    fn request(simplices: &[&[u16]], vertices: u16, betti: &[u16]) -> Vec<u8> {
        let mut raw = b"NSF2\x01\x02\x00\x01".to_vec();
        raw.extend_from_slice(&vertices.to_le_bytes()); raw.extend_from_slice(&(simplices.len() as u16).to_le_bytes());
        for s in simplices { raw.push(s.len() as u8); for v in *s { raw.extend_from_slice(&v.to_le_bytes()); } }
        raw.push(betti.len() as u8); for b in betti { raw.extend_from_slice(&b.to_le_bytes()); } raw
    }
    #[test] fn point() { assert_eq!(check(&request(&[&[0]], 1, &[1])).unwrap().as_slice(), b"NSF2O1\x01\x01\x00\x00\x00\x01\x00"); }
    #[test] fn disconnected() { assert!(check(&request(&[&[0], &[1]], 2, &[2])).is_ok()); }
    #[test] fn triangle_and_fill() {
        let boundary: &[&[u16]] = &[&[0], &[1], &[2], &[0,1], &[0,2], &[1,2]];
        assert!(check(&request(boundary, 3, &[1,1])).is_ok());
        let mut filled = boundary.to_vec(); filled.push(&[0,1,2]);
        assert!(check(&request(&filled, 3, &[1,0,0])).is_ok());
        assert_eq!(check(&request(&filled, 3, &[1,1,0])), Err(Fault::Candidate));
    }
    #[test] fn missing_face() { assert_eq!(check(&request(&[&[0], &[1], &[2], &[0,1,2]],3,&[1,0,0])), Err(Fault::Face)); }
    #[test] fn bad_policy() { let mut raw=request(&[&[0]],1,&[1]); raw[5]=3; assert_eq!(check(&raw),Err(Fault::Policy)); }
    #[test] fn truncation_and_suffix() {
        let raw=request(&[&[0]],1,&[1]);
        for n in 0..raw.len() { assert!(check(&raw[..n]).is_err()); }
        let mut extra=raw; extra.push(0); assert_eq!(check(&extra),Err(Fault::Malformed));
    }
    #[test] fn order() { assert_eq!(check(&request(&[&[1], &[0]],2,&[2])),Err(Fault::Order)); }
}
