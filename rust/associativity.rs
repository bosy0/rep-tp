// à quelle fréquence x*(y+z) == x*y + x*z ? x, y, z uniformes dans [0, 1)
// mêmes tirages que les versions python et c

const N: u64 = 1_000_000;
const SEED: u64 = 35700;

// 2^-53 et 2^-24, exacts
const D: f64 = 1.0 / (1u64 << 53) as f64;
const F: f32 = 1.0 / (1u32 << 24) as f32;

fn splitmix64(state: &mut u64) -> u64 {
    *state = state.wrapping_add(0x9E3779B97F4A7C15);
    let mut z = *state;
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58476D1CE4E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D049BB133111EB);
    z ^ (z >> 31)
}

fn main() {
    let mut state = SEED;
    let mut ok_double: u64 = 0;
    let mut ok_float: u64 = 0;

    for _ in 0..N {
        let a = splitmix64(&mut state);
        let b = splitmix64(&mut state);
        let c = splitmix64(&mut state);

        let (x, y, z) = ((a >> 11) as f64 * D, (b >> 11) as f64 * D, (c >> 11) as f64 * D);
        if x * (y + z) == x * y + x * z {
            ok_double += 1;
        }

        let (x, y, z) = ((a >> 40) as f32 * F, (b >> 40) as f32 * F, (c >> 40) as f32 * F);
        if x * (y + z) == x * y + x * z {
            ok_float += 1;
        }
    }

    println!("double: {:.4} % ({} / {})", 100.0 * ok_double as f64 / N as f64, ok_double, N);
    println!("float: {:.4} % ({} / {})", 100.0 * ok_float as f64 / N as f64, ok_float, N);
}
