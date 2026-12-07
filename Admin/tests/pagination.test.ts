import { test } from 'node:test';
import assert from 'node:assert/strict';
import { paginate, pageNumbers, PAGE_SIZE } from '../src/pagination.ts';

const rows = Array.from({ length: 158 }, (_, i) => i + 1);

test('page size is 20', () => assert.equal(PAGE_SIZE, 20));

test('first and last page slices', () => {
  const p1 = paginate(rows, 1);
  assert.deepEqual([p1.items.length, p1.items[0], p1.from, p1.to, p1.totalPages], [20, 1, 1, 20, 8]);
  const p8 = paginate(rows, 8);
  assert.deepEqual([p8.items, p8.from, p8.to], [rows.slice(140), 141, 158]);
});

test('clamps page above total and invalid page', () => {
  assert.equal(paginate([1, 2, 3], 8).page, 1);
  assert.deepEqual(paginate([1, 2, 3], 8).items, [1, 2, 3]);
  assert.equal(paginate(rows, 99).page, 8);
  assert.equal(paginate(rows, 0).page, 1);
  assert.equal(paginate(rows, Number.NaN).page, 1);
});

test('empty list', () => {
  assert.deepEqual(paginate([], 3), { items: [], page: 1, totalPages: 1, from: 0, to: 0 });
});

test('exactly one page', () => {
  assert.equal(paginate(rows.slice(0, 20), 1).totalPages, 1);
  assert.equal(paginate(rows.slice(0, 21), 1).totalPages, 2);
});

test('pageNumbers', () => {
  assert.deepEqual(pageNumbers(3, 5), [1, 2, 3, 4, 5]);
  assert.deepEqual(pageNumbers(1, 8), [1, 2, '…', 8]);
  assert.deepEqual(pageNumbers(5, 10), [1, '…', 4, 5, 6, '…', 10]);
  assert.deepEqual(pageNumbers(10, 10), [1, '…', 9, 10]);
  assert.deepEqual(pageNumbers(3, 10), [1, 2, 3, 4, '…', 10]);
});
