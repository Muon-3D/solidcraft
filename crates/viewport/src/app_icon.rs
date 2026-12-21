//! Muon CAD monogram rasterised for the native window and packaging.

/// Render a square application icon in straight-alpha, row-major RGBA.
pub fn rgba(size: usize) -> Result<Vec<u8>, String> {
    if !(1..=2048).contains(&size) {
        return Err("icon size must be 1..=2048".into());
    }
    let points = [[16.0_f32, 44.0], [16.0, 20.0], [32.0, 36.0], [48.0, 20.0], [48.0, 44.0]];
    let mut rgba = Vec::with_capacity(size * size * 4);
    for y in 0..size {
        for x in 0..size {
            let mut coverage = 0;
            for dy in [0.125, 0.375, 0.625, 0.875] {
                for dx in [0.125, 0.375, 0.625, 0.875] {
                    let (px, py) = ((x as f32 + dx) * 64.0 / size as f32, (y as f32 + dy) * 64.0 / size as f32);
                    if points.windows(2).any(|edge| {
                        let [ax, ay] = edge[0];
                        let (vx, vy) = (edge[1][0] - ax, edge[1][1] - ay);
                        let t = (((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy)).clamp(0.0, 1.0);
                        (px - ax - t * vx).powi(2) + (py - ay - t * vy).powi(2) <= 16.0
                    }) {
                        coverage += 1;
                    }
                }
            }
            let alpha = (coverage * 255 / 16) as u8;
            let pixel = if alpha == 0 { [0, 0, 0, 0] } else { [128, 214, 209, alpha] };
            rgba.extend_from_slice(&pixel);
        }
    }
    Ok(rgba)
}

#[cfg(test)]
mod tests {
    #[test]
    fn mark_has_transparent_margins_and_a_teal_stroke() {
        for size in [16, 32, 256] {
            let pixels = super::rgba(size).expect("valid size");
            assert_eq!(pixels.len(), size * size * 4);
            assert_eq!(&pixels[..4], &[0, 0, 0, 0]);
            assert!(pixels.chunks_exact(4).any(|pixel| pixel == [128, 214, 209, 255]));
        }
        assert!(super::rgba(0).is_err());
        assert!(super::rgba(2049).is_err());
    }
}
