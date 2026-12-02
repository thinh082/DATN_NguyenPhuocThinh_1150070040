# Toast thông báo + chỉnh kích thước web admin — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Thay khối chữ thông báo cứng và hộp thoại chỉ-báo-tin bằng toast (xanh lá/ vàng/ đỏ) trên app mobile (`Client/`) và web admin (`Admin/`), đồng thời thu nhỏ tiêu đề trang và tăng cỡ chữ bảng trên web.

**Architecture:** Mỗi bên có một store toast toàn cục thuần JS (`showToast`, `dismissToast`, `subscribe`, `getToasts`) và một component `ToastViewport` đọc store bằng `useSyncExternalStore`. Không Provider, không hook riêng: gọi `showToast(...)` ở bất cứ đâu. Mobile đặt thêm `ToastViewport` bên trong các `Modal` vì Modal RN vẽ đè lên mọi thứ.

**Tech Stack:** Expo SDK 58 / React Native 0.88 / TypeScript (Client); React 19 + Vite + TypeScript, CSS thuần (Admin); `node:test` cho test logic thuần.

**Spec:** `docs/superpowers/specs/2026-12-02-toast-thong-bao-design.md`

## Global Constraints

- KHÔNG thêm dependency mới ở cả `Client/` và `Admin/`.
- Không đổi nội dung chữ của các thông báo hiện có (chỉ đổi cách hiển thị). Với `Alert.alert(title, message)` chuyển sang toast: dùng `message` làm nội dung, bỏ `title`.
- Màu: thành công `success`, cảnh báo `warning`, lỗi `error`. Mobile dùng `Colors.successSurface/successText/success`, `Colors.warningSurface/warningText/warning`, `Colors.dangerSurface/dangerText/danger` trong `Client/constants/colors.ts`. Web dùng biến CSS `--success-bg/--success-text/--success`, `--warning-bg/--warning-text/--warning`, `--danger-bg/--danger-text/--danger`.
- Quy tắc chọn loại khi plan không ghi rõ: thiếu/ sai dữ liệu nhập, đang ngoại tuyến, chưa có dữ liệu → `warning`; khối `catch` hoặc máy chủ trả lỗi → `error`; thao tác hoàn tất → `success`.
- GIỮ NGUYÊN: mọi `Alert.alert` có mảng nút (3 chỗ trong `Client/QuetQrXeScreen.tsx`), ô trạng thái `message` trong `Client/SoatVeScreen.tsx` (mọi `setMessage(...)` giữ như cũ), text hướng dẫn `thongBao` trong `QuetQrXeScreen.tsx`, `window.confirm` trên web, nhãn trạng thái `styles.error` ở `TuyenVaLichSu.tsx:103`.
- Không sửa thư mục `ios/`, `android/` (không tồn tại, CNG). Không thêm comment mới.
- Hằng số: thời gian tự ẩn `3500` ms, tối đa `3` toast cùng lúc.

## Review Focus

1. Toast phát ra khi một `Modal` RN đang mở (Thanh toán, Tra cứu/ Khóa vé ở Soát vé, Camera CCCD) phải nhìn thấy được — người dùng mong thấy toast nổi trên modal. → Task 3, 4 đặt `<ToastViewport />` trong các Modal đó; kiểm tra thủ công ở bước verify.
2. Bấm "Lưu" lặp lại nhiều lần khi lỗi → không được chồng 3 toast giống hệt. → test `dedupes identical toast` ở Task 1, áp dụng y hệt cho Admin ở Task 5.
3. Server trả message rỗng → không hiện toast trống. → test `ignores blank message` ở Task 1.
4. Toast web phải nằm trên modal backdrop (`z-index:30`) — lỗi lưu trong modal trước đây bị che. → Task 5 dùng `z-index:50`; verify thủ công ở Task 6.
5. `useSyncExternalStore` lặp vô hạn nếu `getToasts()` trả mảng mới mỗi lần gọi. → test `getToasts returns stable reference` ở Task 1.

---

### Task 1: Store toast cho mobile (logic thuần + test)

**Files:**
- Create: `Client/services/toastStore.mjs`
- Create: `Client/services/toastStore.d.mts` (theo mẫu cặp `soatVeOffline.mjs` / `soatVeOffline.d.mts`)
- Test: `Client/tests/toastStore.test.mjs`

**Interfaces:**
- Produces (khai báo trong `.d.mts`):
  ```ts
  export type ToastType = 'success' | 'warning' | 'error';
  export type Toast = { id: number; message: string; type: ToastType };
  export const TOAST_DURATION_MS: 3500;
  export const TOAST_MAX: 3;
  export function showToast(message: string, type: ToastType): void;
  export function dismissToast(id: number): void;
  export function getToasts(): readonly Toast[];
  export function subscribe(listener: () => void): () => void;
  export function resetToasts(): void;
  ```
- Hành vi: `showToast` trim message, bỏ qua nếu rỗng; nếu đã có toast cùng `message`+`type` thì không thêm, chỉ hủy timer cũ và đặt lại `setTimeout(dismiss, 3500)`; ngược lại thêm vào cuối, nếu vượt 3 thì bỏ toast cũ nhất (và clear timer của nó). Mọi thay đổi tạo mảng MỚI rồi gọi listener; không thay đổi thì `getToasts()` trả cùng tham chiếu. `resetToasts()` clear mọi timer, đặt mảng rỗng (dùng trong test).

- [ ] **Step 1: Viết test thất bại** `Client/tests/toastStore.test.mjs`:

```js
import { test, beforeEach, mock } from 'node:test';
import assert from 'node:assert/strict';
import { showToast, dismissToast, getToasts, subscribe, resetToasts, TOAST_DURATION_MS, TOAST_MAX } from '../services/toastStore.mjs';

beforeEach(() => { mock.timers.reset(); mock.timers.enable({ apis: ['setTimeout'] }); resetToasts(); });

test('adds toast with type and auto-dismisses after duration', () => {
  showToast('Đã lưu', 'success');
  assert.deepEqual(getToasts().map((t) => [t.message, t.type]), [['Đã lưu', 'success']]);
  mock.timers.tick(TOAST_DURATION_MS - 1);
  assert.equal(getToasts().length, 1);
  mock.timers.tick(1);
  assert.equal(getToasts().length, 0);
});

test('keeps at most TOAST_MAX, dropping oldest', () => {
  ['a', 'b', 'c', 'd'].forEach((m) => showToast(m, 'error'));
  assert.equal(TOAST_MAX, 3);
  assert.deepEqual(getToasts().map((t) => t.message), ['b', 'c', 'd']);
});

test('ignores blank message', () => {
  showToast('   ', 'error');
  assert.equal(getToasts().length, 0);
});

test('dedupes identical toast and restarts its timer', () => {
  showToast('Lỗi', 'error');
  mock.timers.tick(3000);
  showToast('Lỗi', 'error');
  assert.equal(getToasts().length, 1);
  mock.timers.tick(3000);
  assert.equal(getToasts().length, 1);
  mock.timers.tick(500);
  assert.equal(getToasts().length, 0);
});

test('same message with different type is a separate toast', () => {
  showToast('X', 'error');
  showToast('X', 'warning');
  assert.equal(getToasts().length, 2);
});

test('dismissToast removes it and notifies subscribers', () => {
  let calls = 0;
  const unsubscribe = subscribe(() => { calls++; });
  showToast('A', 'warning');
  dismissToast(getToasts()[0].id);
  assert.equal(getToasts().length, 0);
  assert.equal(calls, 2);
  unsubscribe();
  showToast('B', 'warning');
  assert.equal(calls, 2);
});

test('getToasts returns stable reference when nothing changes', () => {
  showToast('A', 'success');
  assert.equal(getToasts(), getToasts());
});
```

- [ ] **Step 2: Chạy test, xác nhận FAIL**
  Run (trong `Client/`): `node --test tests/toastStore.test.mjs`
  Expected: FAIL, lỗi không tìm thấy module `../services/toastStore.mjs`.

- [ ] **Step 3: Viết `Client/services/toastStore.mjs` và `toastStore.d.mts`** theo Interfaces ở trên (id tăng dần bằng biến đếm module; timer lưu trong `Map<number, ReturnType<typeof setTimeout>>`).

- [ ] **Step 4: Chạy test, xác nhận PASS**
  Run: `node --test tests/` → tất cả test (gồm `soatVeOffline.test.mjs`) PASS.

- [ ] **Step 5: Commit**
  ```bash
  git add Client/services/toastStore.mjs Client/services/toastStore.d.mts Client/tests/toastStore.test.mjs
  git commit -m "feat(client): add global toast store"
  ```

### Task 2: `ToastViewport` mobile và gắn vào gốc app

**Files:**
- Create: `Client/components/Toast.tsx`
- Create: `Client/Root.tsx`
- Modify: `Client/index.ts` (đăng ký `Root` thay vì `App`)

**Interfaces:**
- Consumes: Task 1 (`showToast`, `dismissToast`, `getToasts`, `subscribe`, `ToastType`).
- Produces: `Client/components/Toast.tsx` export `ToastViewport(): JSX.Element` và re-export `showToast`, `type ToastType`. Các màn hình import `import { showToast, ToastViewport } from './components/Toast';`.

- [ ] **Step 1: Viết `ToastViewport`** trong `Client/components/Toast.tsx`:
  - `const toasts = useSyncExternalStore(subscribe, getToasts, getToasts);`
  - Container: `View` `position:'absolute'`, `top: headerInset + 8` (import `headerInset` từ `./MobileUi`), `left:16`, `right:16`, `zIndex:1000`, `elevation:10`, `gap:8`, `pointerEvents="box-none"`.
  - Mỗi toast: `Pressable` (`onPress={() => dismissToast(t.id)}`, `accessibilityRole="alert"`, `accessibilityLiveRegion="polite"`), `flexDirection:'row'`, `alignItems:'center'`, `gap:10`, `padding:12`, `borderRadius:12`, `borderLeftWidth:4`, bóng nhẹ; nền/ chữ/ viền theo bảng:

    | type | nền | chữ | viền | icon (Ionicons qua `Icon`) |
    |---|---|---|---|---|
    | success | `Colors.successSurface` | `Colors.successText` | `Colors.success` | `checkmark-circle-outline` |
    | warning | `Colors.warningSurface` | `Colors.warningText` | `Colors.warning` | `warning-outline` |
    | error | `Colors.dangerSurface` | `Colors.dangerText` | `Colors.danger` | `alert-circle-outline` |

  - Text `flex:1`, `fontSize:14`, `fontWeight:'600'`.
- [ ] **Step 2: Tạo `Client/Root.tsx`**: `export default function Root()` trả `<View style={{ flex: 1 }}><App /><ToastViewport /></View>`.
- [ ] **Step 3: Sửa `Client/index.ts`**: `import Root from './Root';` và `registerRootComponent(Root);` (giữ nguyên các comment đang có).
- [ ] **Step 4: Typecheck** — Run (trong `Client/`): `npx tsc --noEmit` → không lỗi.
- [ ] **Step 5: Commit** — `git add Client/components/Toast.tsx Client/Root.tsx Client/index.ts && git commit -m "feat(client): render toast viewport at app root"`

### Task 3: Chuyển màn hình hành khách sang toast

**Files (Modify):** `Client/App.tsx`, `Client/DangKyScreen.tsx`, `Client/HoSoCaNhan.tsx`, `Client/HoSoHanhKhach.tsx`, `Client/components/StepPager.tsx`, `Client/ThanhToanMoPhongModal.tsx`, `Client/TuyenVaLichSu.tsx`

**Interfaces:**
- Consumes: Task 2 (`showToast(message, type)`, `ToastViewport`).
- Produces: `StepPager` không còn prop `error` (chữ ký mới: `{ ref, pages, busy, nextLabel }`).

Thay mỗi lệnh theo bảng (số dòng theo bản hiện tại, có thể lệch nhẹ). "xóa" = xóa lệnh clear (`setX('')`) vì không còn state.

- [ ] **Step 1: `App.tsx`**
  - Xóa state `thongBaoLoi` (dòng 59) và `<ErrorBanner message={thongBaoLoi} />` (384); xóa mọi `setThongBaoLoi('')` (184, trong `onRegistered` ở 373).
  - 111 → `warning`; 192, 195 → `error`.
  - Xóa state `loiMienPhi` (77) và `setLoiMienPhi('')` (265); 272 → `warning`; 289 → `error`; dòng 658 chỉ còn text mặc định (`'Từ 01/10/2026, …'`).
  - `Alert.alert`: 253, 310, 341, 344 → `error`; 317, 448, 550, 567, 609, 639 → `warning`; 327 → `success`.
  - Thêm `<ToastViewport />` làm phần tử con cuối bên trong `<Modal visible={chonViVisible} …>` (815).
  - Bỏ `ErrorBanner` (và `Alert` nếu không còn dùng) khỏi import.
- [ ] **Step 2: `DangKyScreen.tsx`** — xóa state `error`, `<ErrorBanner …/>` (44), `setError('')` (23). 19, 20, 21 → `warning`; 25, 28 → `error`; `Alert.alert` 26 → `success`.
- [ ] **Step 3: `StepPager.tsx`** — bỏ prop `error` khỏi kiểu và destructuring, xóa `{!!error && <ErrorBanner …/>}` (39) và import thừa.
- [ ] **Step 4: `HoSoCaNhan.tsx`** — xóa state `error`, các `setError('')`, bỏ `error={error}` ở `StepPager` (246). 72, 100, 112, 123, 148 → `error`; 82, 130, 137, 157 → `warning`; `Alert.alert` 98, 111 → `success`. Thêm `<ToastViewport />` cuối bên trong `<Modal visible={cameraOpen} …>` (247).
- [ ] **Step 5: `HoSoHanhKhach.tsx`** — xóa state `error`, `setError('')`, bỏ `error={error}` (141). 32, 50, 76 → `error`; 41, 58 → `warning`; `Alert.alert` 75 → `success`.
- [ ] **Step 6: `ThanhToanMoPhongModal.tsx`** — xóa state `thongBao`, `setThongBao('')` (40, 49), `<ErrorBanner …/>` (118). `Alert.alert` 59 → `success`; 62 + 63 gộp thành MỘT `showToast('Giao dịch mô phỏng thất bại. Bạn có thể chọn Thử lại hoặc Hủy đơn.', 'error')`; 65 → `warning`; 69, 72 → `error`. Thêm `<ToastViewport />` cuối bên trong `<Modal>` (79).
- [ ] **Step 7: `TuyenVaLichSu.tsx`** — giữ state `error` (để biết khi nào hiện nút "Thử lại"), nhưng trong `catch` (27, 35, 79) gọi thêm `showToast(msg, 'error')` với cùng chuỗi. Ở 65 và 85 bỏ `<ErrorBanner message={error} />`, giữ `View styles.errorBox` + nút "Thử lại". Dòng 103 không đổi.
- [ ] **Step 8: Verify** — trong `Client/`: `npx tsc --noEmit` → không lỗi; `node --test tests/` → PASS. Kiểm tra `grep -n "ErrorBanner\|setThongBaoLoi\|setLoiMienPhi" *.tsx components/StepPager.tsx` chỉ còn định nghĩa trong `MobileUi.tsx` (chưa xóa ở task này).
- [ ] **Step 9: Commit** — `git add Client && git commit -m "feat(client): show passenger notifications as toasts"`

### Task 4: Chuyển Alert báo tin ở Soát vé + dọn `ErrorBanner`

**Files (Modify):** `Client/SoatVeScreen.tsx`, `Client/components/MobileUi.tsx`

**Interfaces:** Consumes Task 2. Sau task này `ErrorBanner` không còn tồn tại.

- [ ] **Step 1: `SoatVeScreen.tsx`** — chỉ đổi `Alert.alert` (KHÔNG đổi bất kỳ `setMessage`): 315, 321, 338, 382 → `warning`; 341, 369, 373, 401, 404 → `error`; 362, 394 → `success`. Thêm `<ToastViewport />` cuối bên trong `<Modal visible={lookupModal} …>` (614) và `<Modal visible={lockModal} …>` (721). Bỏ `Alert` khỏi import nếu hết dùng.
- [ ] **Step 2: `MobileUi.tsx`** — xóa `ErrorBanner` và style `error`, `errorText` (148–149).
- [ ] **Step 3: Verify** — `npx tsc --noEmit` không lỗi; `node --test tests/` PASS; `grep -rn "ErrorBanner" --include=*.tsx . | grep -v node_modules` không ra kết quả; `grep -n "Alert.alert" *.tsx` chỉ còn 3 chỗ trong `QuetQrXeScreen.tsx`.
- [ ] **Step 4: Kiểm tra thủ công (Expo Go)** — `npx expo start`: đăng nhập sai mật khẩu → toast đỏ dưới thanh trạng thái, tự ẩn ~3,5 s, bấm để đóng; đăng ký để trống → toast vàng; mở modal thanh toán, giả lập thất bại → toast đỏ nổi trên modal; màn Soát vé: ô trạng thái kết quả quét vẫn như cũ, bấm tra cứu với ô trống → toast vàng trên modal.
- [ ] **Step 5: Commit** — `git add Client && git commit -m "feat(client): toast for inspector notices, remove ErrorBanner"`

### Task 5: Store + `ToastViewport` cho web admin

**Files:**
- Create: `Admin/src/toastStore.ts` — cùng API và hành vi như Task 1 (bản TypeScript; copy logic từ `Client/services/toastStore.mjs`).
- Create: `Admin/src/Toast.tsx` — `export function ToastViewport()`; re-export `showToast`.
- Modify: `Admin/src/main.tsx:1890-1894` — render `<><App /><ToastViewport /></></React.StrictMode>`.
- Modify: `Admin/src/style.css` — thêm biến và class toast.

**Interfaces:** Produces `showToast(message: string, type: 'success' | 'warning' | 'error'): void` import từ `./Toast`.

- [ ] **Step 1: Viết `toastStore.ts`** (hằng số 3500 ms, tối đa 3, dedupe, bỏ message rỗng, `getToasts()` tham chiếu ổn định).
- [ ] **Step 2: Viết `ToastViewport`**: `useSyncExternalStore(subscribe, getToasts)`; `<div className="toast-viewport" aria-live="polite">`, mỗi toast `<button type="button" className={\`toast ${t.type}\`} role="alert" onClick={() => dismissToast(t.id)}>` gồm icon lucide (`CheckCircle2` / `AlertTriangle` / `XCircle`, size 18) + `<span>{t.message}</span>`.
- [ ] **Step 3: CSS** — trong `:root` thêm `--warning: #D97706;` và `--danger: #DC2626;`. Thêm cuối file (sau khối `@media` cuối):
  ```css
  .toast-viewport{position:fixed;top:82px;right:24px;z-index:50;display:flex;flex-direction:column;gap:10px;width:min(380px,calc(100vw - 32px))}
  .toast{display:flex;align-items:flex-start;gap:10px;width:100%;text-align:left;border:0;border-left:4px solid;border-radius:10px;padding:12px 14px;font-size:13px;font-weight:600;line-height:1.4;box-shadow:0 8px 24px rgba(15,23,42,.14);animation:toast-in .18s ease-out}
  .toast svg{flex:none;margin-top:1px}
  .toast.success{background:var(--success-bg);color:var(--success-text);border-color:var(--success)}
  .toast.warning{background:var(--warning-bg);color:var(--warning-text);border-color:var(--warning)}
  .toast.error{background:var(--danger-bg);color:var(--danger-text);border-color:var(--danger)}
  @keyframes toast-in{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
  ```
- [ ] **Step 4: Verify** — trong `Admin/`: `npm run build` → thành công, không lỗi TypeScript.
- [ ] **Step 5: Commit** — `git add Admin/src && git commit -m "feat(admin): add toast store and viewport"`

### Task 6: Chuyển thông báo web admin sang toast + toast thành công

**Files (Modify):** `Admin/src/main.tsx`, `Admin/src/style.css`

**Interfaces:** Consumes Task 5 (`showToast` từ `./Toast`).

- [ ] **Step 1: Bỏ khối `.error`** — với mỗi component `NewTrip` (519–563), `NewPattern` (623–706), `ViewPatternModal` (868–888), `Login` (954–1012), `Dashboard` (1052–1207), `DataPage` (1348–1477): xóa state `error`, mọi `setError('')`, và `{error && <div className="error">{error}</div>}`. Mỗi `setError(x)` còn lại → `showToast(x, type)`:
  - `warning`: 663, 667, 671 (kiểm tra nhập lộ trình).
  - `error`: 528, 545, 632, 688, 873, 972, 1082, 1363, 1385, 1412.
- [ ] **Step 2: Đổi `alert()`** — 451, 462, 478, 485 → `error`; 640 → `warning`.
- [ ] **Step 3: Thêm toast thành công** (ngay sau khi gọi API thành công, trước `load()`/`done()`):
  - `NewTrip` submit → `showToast('Đã tạo chuyến xe.', 'success')`
  - `NewPattern` submit → `showToast('Đã tạo lộ trình.', 'success')`
  - `DataPage.action` → `showToast('Đã cập nhật.', 'success')`
  - `DataPage.save` → `showToast('Đã lưu thành công.', 'success')`
  - `downloadCsv` sau `a.click()` → `showToast('Đã xuất tệp CSV.', 'success')`
- [ ] **Step 4: Xóa rule `.error{…}`** trong `style.css` nếu `grep -n 'className="error"' Admin/src/main.tsx` không còn kết quả.
- [ ] **Step 5: Verify** — `npm run build` thành công; `grep -n "setError\|alert(" Admin/src/main.tsx` không còn kết quả (`window.confirm` được giữ).
- [ ] **Step 6: Commit** — `git add Admin/src && git commit -m "feat(admin): replace inline errors and alerts with toasts"`

### Task 7: Thu nhỏ tiêu đề trang, tăng cỡ chữ bảng (web admin)

**Files (Modify):** `Admin/src/style.css` (dòng 24 là một dòng CSS rút gọn rất dài; sửa tại chỗ bằng thay chuỗi chính xác, KHÔNG append override vì sẽ đè `@media`).

- [ ] **Step 1: Vùng tiêu đề (`.page-heading`, mục tiêu ~1/2 chiều cao)** — thay chuỗi:

  | Cũ | Mới |
  |---|---|
  | `.content{max-width:1600px;padding:37px 40px 20px;margin:auto}` | `.content{max-width:1600px;padding:18px 40px 20px;margin:auto}` |
  | `.page-heading{display:flex;justify-content:space-between;align-items:end;gap:20px;margin-bottom:26px}` | `.page-heading{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-bottom:12px}.page-heading .btn{padding:8px 13px}` |
  | `.page-heading p,.panel-head p,.table-toolbar p{font-size:12px;color:var(--muted);margin-top:7px}` | `.page-heading p,.panel-head p,.table-toolbar p{font-size:12px;color:var(--muted);margin-top:7px}.page-heading p{margin-top:2px}` (phải đặt SAU rule chung này, nếu không sẽ bị đè) |
  | `.page-heading h1{font-size:27px;letter-spacing:-1px;margin-top:8px;color:var(--text)}` | `.page-heading h1{font-size:20px;letter-spacing:-.6px;margin-top:3px;color:var(--text)}` |
  | (trong `@media(max-width:760px)`) `.page-heading h1{font-size:23px}` | `.page-heading h1{font-size:18px}` |

- [ ] **Step 2: Vùng bảng (tăng cỡ chữ)** — thay chuỗi:

  | Cũ | Mới |
  |---|---|
  | `.table-toolbar h2{margin:0}` | `.table-toolbar h2{margin:0;font-size:17px}.table-toolbar p{font-size:13px}` |
  | `.search input{outline:0;border:0;background:transparent;width:190px;font-size:11px;color:var(--text)}` | `.search input{outline:0;border:0;background:transparent;width:190px;font-size:13px;color:var(--text)}` |
  | `th{background:var(--background);padding:13px 22px;color:var(--muted);font-size:9px;` | `th{background:var(--background);padding:13px 22px;color:var(--muted);font-size:11px;` |
  | `td{padding:14px 22px;border-top:1px solid var(--border);font-size:11px;color:var(--secondary);max-width:260px;` | `td{padding:14px 22px;border-top:1px solid var(--border);font-size:13px;color:var(--secondary);max-width:300px;` |
  | `.badge{display:inline-block;background:var(--success-bg);color:var(--success-text);border-radius:20px;padding:5px 9px;font-size:10px;` | `.badge{display:inline-block;background:var(--success-bg);color:var(--success-text);border-radius:20px;padding:5px 10px;font-size:12px;` |
  | `.row-actions button{background:none;border:0;padding:0;color:var(--primary);font-size:11px;` | `.row-actions button{background:none;border:0;padding:0;color:var(--primary);font-size:13px;` |

- [ ] **Step 3: Verify** — `npm run build` thành công. Chạy backend (`dotnet run --project Server --launch-profile http -- --urls "http://0.0.0.0:5056"`) và `npm run dev` trong `Admin/`, mở `http://localhost:5173`:
  - Trang Tuyến xe: phần tiêu đề "Tuyến xe." thấp khoảng một nửa so với trước, nút "Thêm mới" nằm giữa theo chiều dọc; chữ trong bảng to rõ hơn.
  - Bảng điều khiển: tiêu đề cũng gọn lại, thẻ số liệu không vỡ bố cục.
  - Thu hẹp cửa sổ < 760px: tiêu đề 18px, không tràn.
  - Mở "Thêm mới" ở Tài khoản, bỏ trống họ tên → bấm lưu → toast đỏ "Cần họ tên và mật khẩu ít nhất 8 ký tự." hiện góc trên phải, NỔI TRÊN modal; lưu hợp lệ → toast xanh.
  - Tạo lộ trình chỉ 1 trạm → toast vàng.
- [ ] **Step 4: Commit** — `git add Admin/src/style.css && git commit -m "style(admin): compact page heading, larger table text"`
