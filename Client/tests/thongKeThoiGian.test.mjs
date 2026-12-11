import { test } from 'node:test';
import assert from 'node:assert/strict';
import { tomTatThoiGian } from '../services/thongKeThoiGian.mjs';

test('TC: tom tat rong khi chua co so do', () => {
  assert.deepEqual(tomTatThoiGian([]), { soMau: 0, trungBinh: null, trungVi: null, p95: null, lonNhat: null });
});

test('TC: p95 theo hang gan nhat tren 100 mau 1..100 ms', () => {
  const kq = tomTatThoiGian(Array.from({ length: 100 }, (_, i) => i + 1));
  assert.equal(kq.soMau, 100);
  assert.equal(kq.trungBinh, 50.5);
  assert.equal(kq.trungVi, 50);
  assert.equal(kq.p95, 95);
  assert.equal(kq.lonNhat, 100);
});

test('TC: bo qua gia tri khong hop le va khong phu thuoc thu tu', () => {
  const kq = tomTatThoiGian([30, Number.NaN, 10, -5, 20, Infinity]);
  assert.equal(kq.soMau, 3);
  assert.equal(kq.trungVi, 20);
  assert.equal(kq.p95, 30);
});
