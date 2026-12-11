// Tom tat so do thoi gian (ms): so mau, trung binh, trung vi, p95 (nearest-rank), lon nhat.
export function tomTatThoiGian(giaTri) {
  const ds = giaTri.filter(x => Number.isFinite(x) && x >= 0).sort((a, b) => a - b);
  const n = ds.length;
  if (n === 0) return { soMau: 0, trungBinh: null, trungVi: null, p95: null, lonNhat: null };
  const hang = p => ds[Math.max(0, Math.ceil(p * n) - 1)];
  const tron = x => Math.round(x * 100) / 100;
  return { soMau: n, trungBinh: tron(ds.reduce((s, x) => s + x, 0) / n), trungVi: tron(hang(0.5)), p95: tron(hang(0.95)), lonNhat: tron(ds[n - 1]) };
}
