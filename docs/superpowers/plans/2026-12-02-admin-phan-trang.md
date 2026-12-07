# Phân trang bảng dữ liệu web admin — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mọi bảng trong `DataPage` của web admin (Tuyến xe, Lộ trình, Trạm dừng, Phương tiện, Thiết bị, Chuyến xe, Biểu giá, Tài khoản, …) hiển thị tối đa 20 dòng mỗi trang, có thanh chuyển trang dưới bảng.

**Architecture:** Phân trang phía client. `DataPage` đã tải toàn bộ `rows` rồi lọc thành `filtered`; chỉ cần cắt `filtered` theo trang hiện tại. Logic cắt trang và tính dãy số trang nằm trong module thuần `Admin/src/pagination.ts` (có test bằng `node --test`), phần UI là component `Pagination` nhỏ trong `Admin/src/Pagination.tsx`. Không đổi API backend.

**Tech Stack:** React 19 + Vite + TypeScript, CSS thuần, `lucide-react` (đã có), Node 22.14 `--experimental-strip-types` để chạy test TS.

**Spec:** Yêu cầu người dùng (2026-12-02): "chưa có phân trang ở view ở admin, 1 trang tối đa 20 dòng ở tuyến xe vân vân". Không có tài liệu spec riêng.

## Global Constraints

- Kích thước trang cố định `20` (hằng `PAGE_SIZE`). Không có chọn số dòng/trang.
- Không thêm dependency. Không đổi backend. Không thêm comment mới.
- Áp dụng cho `DataPage` (mọi trang trừ Bảng điều khiển). Không đổi `Dashboard`.
- Chữ "N bản ghi" ở toolbar giữ nguyên ý nghĩa là tổng số bản ghi sau khi lọc (`filtered.length`), không phải số dòng trên trang.
- **Thứ tự thực hiện:** làm SAU khi plan `2026-12-02-toast-thong-bao.md` đã xong và commit (đều sửa `Admin/src/main.tsx` và `style.css`). Plan này không dùng số dòng; định vị theo đoạn code được trích.

## Review Focus

1. Đang ở trang 8 rồi gõ tìm kiếm còn 3 kết quả → phải về trang 1 và thấy 3 kết quả, không phải bảng trống. → test `clamps page above total` (Task 1) + reset trang khi `search` đổi (Task 2).
2. Xóa/ khóa/ lưu một dòng ở trang cuối rồi `load()` lại làm số trang giảm → vẫn hiện trang hợp lệ cuối cùng, không trống. → test `clamps page above total` + Task 2 dùng `paginate(...).page` (đã kẹp) để hiển thị.
3. Danh sách rỗng → không hiện thanh phân trang, khối "Chưa có dữ liệu" như cũ. → test `empty list` + Task 2 Step 2.
4. Đủ đúng 20 dòng → chỉ 1 trang, không hiện thanh phân trang. → test `exactly one page`.
5. Nhiều trang (vd 158 tuyến = 8 trang, 200 vé = 10 trang) → thanh số trang không quá dài. → test `pageNumbers` với dấu `…`.

---

### Task 1: Module phân trang thuần + test

**Files:**
- Create: `Admin/src/pagination.ts`
- Test: `Admin/tests/pagination.test.ts`
- Modify: `Admin/package.json` (thêm script `"test": "node --experimental-strip-types --test tests/"`)

**Interfaces:**
- Produces:
  ```ts
  export const PAGE_SIZE = 20;
  export type PageSlice<T> = { items: T[]; page: number; totalPages: number; from: number; to: number };
  export function paginate<T>(rows: readonly T[], page: number, size?: number): PageSlice<T>;
  export function pageNumbers(current: number, total: number): (number | '…')[];
  ```
- `paginate`: `totalPages = max(1, ceil(rows.length / size))`; `page` kẹp vào `[1, totalPages]` (giá trị không phải số nguyên dương → 1); `from`/`to` là chỉ số 1-based của dòng đầu/cuối trên trang, cả hai `0` khi rỗng.
- `pageNumbers`: `total <= 7` → `[1..total]`; ngược lại luôn có `1`, `total`, và `current-1..current+1` (kẹp trong `[1,total]`), chỗ hở chèn `'…'`. Chỉ dùng cú pháp TS có thể "strip" (không `enum`, không `namespace`) vì `erasableSyntaxOnly`.

- [ ] **Step 1: Viết test thất bại** `Admin/tests/pagination.test.ts`:

```ts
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
```

- [ ] **Step 2: Chạy test, xác nhận FAIL** — trong `Admin/`: `npm test` → FAIL vì không tìm thấy `../src/pagination.ts`.
- [ ] **Step 3: Viết `Admin/src/pagination.ts`** theo Interfaces.
- [ ] **Step 4: Chạy test, xác nhận PASS** — `npm test` → PASS; `npm run build` → thành công (thư mục `tests/` nằm ngoài `include: ["src"]` nên không ảnh hưởng build).
- [ ] **Step 5: Commit** — `git add Admin/src/pagination.ts Admin/tests/pagination.test.ts Admin/package.json && git commit -m "feat(admin): add client-side pagination helpers"`

### Task 2: Thanh phân trang trong `DataPage`

**Files:**
- Create: `Admin/src/Pagination.tsx`
- Modify: `Admin/src/main.tsx` (component `DataPage`)
- Modify: `Admin/src/style.css` (thêm cuối file)

**Interfaces:**
- Consumes: Task 1 (`paginate`, `pageNumbers`, `PAGE_SIZE`).
- Produces: `export function Pagination({ page, totalPages, from, to, total, onChange }: { page: number; totalPages: number; from: number; to: number; total: number; onChange: (page: number) => void })` — trả `null` khi `totalPages <= 1`.

- [ ] **Step 1: Viết `Pagination.tsx`**: `<div className="pagination">` gồm
  - trái: `<span className="pagination-info">Hiển thị {from}–{to} / {total}</span>`
  - phải: `<div className="pagination-pages">` — nút `ChevronLeft` (disabled khi `page === 1`, `aria-label="Trang trước"`), các số từ `pageNumbers(page, totalPages)` (số → `<button className={n === page ? 'page-btn active' : 'page-btn'} aria-current={n === page ? 'page' : undefined}>`; `'…'` → `<span className="page-gap">…</span>`), nút `ChevronRight` (disabled khi `page === totalPages`, `aria-label="Trang sau"`). Mọi nút `type="button"`.
- [ ] **Step 2: Gắn vào `DataPage` trong `main.tsx`**:
  - Thêm state `const [pageNo, setPageNo] = useState(1);` cạnh `const [search, setSearch] = useState('');`.
  - Ngay sau khai báo `const filtered = rows.filter(...)`: `const paged = paginate(filtered, pageNo);`.
  - Trong `onChange` của ô tìm kiếm: `setSearch(e.target.value); setPageNo(1);`.
  - Trong `<tbody>`: đổi `filtered.map(` thành `paged.items.map(` (giữ nguyên nội dung từng dòng và `key`).
  - Ngay sau `</table>` và TRƯỚC khối `{!loading && !filtered.length && (` thêm: `{!loading && <Pagination page={paged.page} totalPages={paged.totalPages} from={paged.from} to={paged.to} total={filtered.length} onChange={(p) => { setPageNo(p); document.querySelector('.table-panel')?.scrollIntoView({ block: 'start', behavior: 'smooth' }); }} />}`
  - Không reset `pageNo` trong `load()` (để sau khi lưu/ khóa vẫn ở trang đang xem; `paginate` tự kẹp). `DataPage` đã được render với `key={page}` nên đổi tab tự về trang 1.
- [ ] **Step 3: CSS** — thêm cuối `style.css`:
  ```css
  .pagination{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 22px;border-top:1px solid var(--border);flex-wrap:wrap}
  .pagination-info{font-size:13px;color:var(--muted)}
  .pagination-pages{display:flex;align-items:center;gap:6px}
  .page-btn,.pagination-pages>button{min-width:34px;height:34px;display:grid;place-items:center;padding:0 8px;border:1px solid var(--border);border-radius:8px;background:var(--surface);color:var(--secondary);font-size:13px;font-weight:600}
  .page-btn:hover:not(:disabled){border-color:var(--primary);color:var(--primary)}
  .page-btn.active{background:var(--primary);border-color:var(--primary);color:#fff}
  .page-gap{padding:0 4px;color:var(--muted)}
  ```
- [ ] **Step 4: Verify** — `npm test` PASS, `npm run build` thành công. Chạy backend + `npm run dev`, mở `http://localhost:5173`:
  - Tuyến xe (158 bản ghi): 20 dòng, dưới bảng "Hiển thị 1–20 / 158", các nút `‹ 1 2 … 8 ›`; bấm `8` → "Hiển thị 141–158 / 158", nút `›` bị mờ.
  - Ở trang 8 gõ "Chợ Lớn" → tự về trang 1, có kết quả.
  - Tab có ≤ 20 bản ghi (vd Thiết bị soát vé) → không có thanh phân trang.
  - Đổi sang tab khác rồi quay lại → về trang 1.
  - Tìm chuỗi không khớp → chỉ hiện "Chưa có dữ liệu", không có thanh phân trang.
- [ ] **Step 5: Commit** — `git add Admin/src && git commit -m "feat(admin): paginate data tables at 20 rows per page"`
