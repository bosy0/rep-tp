// le banquier, en double et en float

// rust écrit e48 au lieu de e+48, on refait le format %.16e du c
fn sci(v: f64, digits: usize) -> String {
    // -inf n'a pas d'exposant, le split plantait
    if !v.is_finite() {
        return format!("{}", v);
    }
    let s = format!("{:.*e}", digits, v);
    let (m, e) = s.split_once('e').unwrap();
    let e: i32 = e.parse().unwrap();
    format!("{}e{}{:02}", m, if e < 0 { '-' } else { '+' }, e.abs())
}

fn main() {
    let mut d: f64 = std::f64::consts::E;
    let mut f: f32 = std::f32::consts::E;

    for n in 1..=50 {
        d = (d - 1.0) * n as f64;
        f = (f - 1.0) * n as f32;
    }
    d -= 1.0;
    f -= 1.0;

    println!("double: {}", sci(d, 16));
    println!("float: {}", sci(f as f64, 8));
}
