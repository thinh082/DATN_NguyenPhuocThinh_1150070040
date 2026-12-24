import * as SQLite from 'expo-sqlite';
import * as SecureStore from 'expo-secure-store';
import * as Crypto from 'expo-crypto';
import { GoiKiemTra, KetQuaOffline, LuotDaQuet, xacThucNgoaiTuyen } from './soatVeOffline.mjs';
import apiClient from './api';
import { tomTatThoiGian, TomTatThoiGian } from './thongKeThoiGian.mjs';

// Xử lý Mở kho SQLCipher
// T6.06 [App] Mở kho SQLCipher
export async function moKho(userId: number) {
  const db = await SQLite.openDatabaseAsync(`smartbus_scan_${userId}.db`);
  if (!await db.getFirstAsync<{ cipher_version: string }>('PRAGMA cipher_version')) {
    await db.closeAsync();
    throw new Error('Cần development build có SQLCipher để lưu dữ liệu ngoại tuyến.');
  }
  const keyName = `smartbus_scan_key_${userId}`;
  let key = await SecureStore.getItemAsync(keyName);
  if (!key) {
    const bytes = await Crypto.getRandomBytesAsync(32);
    key = Array.from(bytes, x => x.toString(16).padStart(2, '0')).join('');
    await SecureStore.setItemAsync(keyName, key);
  }
  if (!/^[0-9a-f]{64}$/.test(key)) throw new Error('Khóa dữ liệu không hợp lệ.');
  await db.execAsync(`PRAGMA key = "x'${key}'";`);
  await db.execAsync('CREATE TABLE IF NOT EXISTS package (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT NOT NULL); CREATE TABLE IF NOT EXISTS events (event_id TEXT PRIMARY KEY, ticket_id TEXT, time_step INTEGER, qr TEXT NOT NULL, reason TEXT NOT NULL, accepted INTEGER NOT NULL, scanned_at TEXT NOT NULL, session_id TEXT NOT NULL);');
  const columns = await db.getAllAsync<{ name: string }>('PRAGMA table_info(events)');
  if (!columns.some(c => c.name === 'package_id')) await db.execAsync('ALTER TABLE events ADD COLUMN package_id TEXT');
  if (!columns.some(c => c.name === 'synced')) await db.execAsync('ALTER TABLE events ADD COLUMN synced INTEGER NOT NULL DEFAULT 0');
  if (!columns.some(c => c.name === 'server_status')) await db.execAsync('ALTER TABLE events ADD COLUMN server_status TEXT');
  if (!columns.some(c => c.name === 'server_reason')) await db.execAsync('ALTER TABLE events ADD COLUMN server_reason TEXT');
  if (!columns.some(c => c.name === 'verify_ms')) await db.execAsync('ALTER TABLE events ADD COLUMN verify_ms REAL');
  if (!columns.some(c => c.name === 'total_ms')) await db.execAsync('ALTER TABLE events ADD COLUMN total_ms REAL');
  return db;
}

// T6.07 [App] Lưu gói vào kho
export async function luuGoi(db: SQLite.SQLiteDatabase, goi: GoiKiemTra) {
  await db.runAsync('INSERT OR REPLACE INTO package (id,data) VALUES (1,?)', JSON.stringify(goi));
}

export async function docGoi(db: SQLite.SQLiteDatabase): Promise<GoiKiemTra | null> {
  const row = await db.getFirstAsync<{ data: string }>('SELECT data FROM package WHERE id=1');
  return row ? JSON.parse(row.data) : null;
}

// T6.09 [App] Kiểm tra rồi lưu lượt quét (synced=0)
export async function quetVaLuu(db: SQLite.SQLiteDatabase, qr: string): Promise<KetQuaOffline> {
  let result: KetQuaOffline = { hopLe: false, maLyDo: 'LOI_LUU_TRU' };
  const batDau = performance.now();
  const eventId = Crypto.randomUUID();
  await db.execAsync('BEGIN IMMEDIATE');
  try {
    const row = await db.getFirstAsync<{ data: string }>('SELECT data FROM package WHERE id=1');
    if (!row) throw new Error('Hãy tải gói dữ liệu trước khi quét.');
    const goi: GoiKiemTra = JSON.parse(row.data);
    if (!goi.packageId) throw new Error('Gói cũ chưa hỗ trợ đồng bộ. Hãy tải lại gói.');
    const prior = await db.getAllAsync<LuotDaQuet>('SELECT ticket_id AS maVe, time_step AS buocThoiGian, (session_id = ?) AS cungChuyen FROM events WHERE accepted=1', goi.phienId);
    const truocXacThuc = performance.now();
    result = xacThucNgoaiTuyen(qr, goi, [...goi.daQuet, ...prior]);
    const verifyMs = performance.now() - truocXacThuc;
    await db.runAsync('INSERT INTO events (event_id,ticket_id,time_step,qr,reason,accepted,scanned_at,session_id,package_id,verify_ms) VALUES (?,?,?,?,?,?,?,?,?,?)',
      eventId, result.maVe ?? null, result.buocThoiGian ?? null, qr.slice(0, 4096), result.maLyDo, result.hopLe ? 1 : 0, new Date().toISOString(), goi.phienId, goi.packageId, verifyMs);
    await db.execAsync('COMMIT');
  } catch (error) {
    await db.execAsync('ROLLBACK');
    throw error;
  }
  // Tong thoi gian tu luc nhan chuoi QR den khi ghi xong ket qua vao kho SQLCipher (khong gom am bao, giao dien).
  await db.runAsync('UPDATE events SET total_ms=? WHERE event_id=?', performance.now() - batDau, eventId);
  return result;
}

type PendingEvent = { event_id: string; package_id: string | null; qr: string; scanned_at: string; accepted: number; reason: string };

// Xử lý Đồng bộ
// T7.03 [App] Gửi từng sự kiện chưa đồng bộ
export async function dongBoNhatKy(db: SQLite.SQLiteDatabase): Promise<{ sent: number; legacy: number; rejected: number; warnings: number; pendingErrors: number }> {
  const events = await db.getAllAsync<PendingEvent>('SELECT event_id, package_id, qr, scanned_at, accepted, reason FROM events WHERE synced=0 ORDER BY rowid');
  let sent = 0, legacy = 0, rejected = 0, warnings = 0, pendingErrors = 0;
  for (const event of events) {
    if (!event.package_id) { legacy++; continue; }
    let response;
    try {
      response = await apiClient.post('/api/SoatVe/dong-bo-su-kien', {
        maSuKien: event.event_id, goiId: event.package_id, qr: event.qr,
        thoiDiemQuet: event.scanned_at, chapNhanTaiThietBi: event.accepted === 1, maLyDoTaiThietBi: event.reason,
      });
    } catch (error: any) {
      if (error.statusCode === 400 || error.statusCode === 409) {
        pendingErrors++;
        // Cập nhật trạng thái lỗi để không làm kẹt hàng đợi của các sự kiện tiếp theo
        await db.runAsync(
          'UPDATE events SET synced=2, server_status=?, server_reason=? WHERE event_id=?',
          'Loi',
          error.message || `HTTP_${error.statusCode}`,
          event.event_id
        );
        continue;
      }
      throw error;
    }
    if (response.data.statusCode !== 200 || response.data.data.maSuKien !== event.event_id)
      throw new Error('Máy chủ chưa xác nhận sự kiện.');
    const { trangThai, maLyDo } = response.data.data;
    await db.runAsync('UPDATE events SET synced=1, server_status=?, server_reason=? WHERE event_id=?', trangThai, maLyDo, event.event_id);
    if (event.accepted === 1 && trangThai !== 'ChapNhan') rejected++;
    if (maLyDo === 'STALE_REVOCATION') warnings++;
    sent++;
  }
  return { sent, legacy, rejected, warnings, pendingErrors };
}

export async function layThongKeDongBo(db: SQLite.SQLiteDatabase): Promise<{
  choXuLy: number;
  biLoi: number;
  daDongBo: number;
  danhSachLoi: Array<{ event_id: string; server_reason: string | null; scanned_at: string }>;
}> {
  const rows = await db.getAllAsync<{ event_id: string; synced: number; server_reason: string | null; scanned_at: string }>(
    'SELECT event_id, synced, server_reason, scanned_at FROM events WHERE synced != 1'
  );
  const choXuLy = rows.filter(r => r.synced === 0).length;
  const biLoi = rows.filter(r => r.synced === 2).length;
  const daDongBoRow = await db.getFirstAsync<{ count: number }>('SELECT count(*) as count FROM events WHERE synced = 1');
  return {
    choXuLy,
    biLoi,
    daDongBo: daDongBoRow?.count ?? 0,
    danhSachLoi: rows.filter(r => r.synced === 2).map(r => ({
      event_id: r.event_id,
      server_reason: r.server_reason,
      scanned_at: r.scanned_at,
    })),
  };
}

export async function datLaiSuKienLoi(db: SQLite.SQLiteDatabase): Promise<void> {
  await db.runAsync('UPDATE events SET synced=0 WHERE synced=2');
}

export async function boQuaSuKienLoi(db: SQLite.SQLiteDatabase): Promise<void> {
  await db.runAsync('UPDATE events SET synced=3 WHERE synced=2');
}

export async function layThongKeThoiGian(db: SQLite.SQLiteDatabase): Promise<{ xacThuc: TomTatThoiGian; tong: TomTatThoiGian }> {
  const rows = await db.getAllAsync<{ verify_ms: number; total_ms: number | null }>('SELECT verify_ms, total_ms FROM events WHERE verify_ms IS NOT NULL');
  return { xacThuc: tomTatThoiGian(rows.map(r => r.verify_ms)), tong: tomTatThoiGian(rows.filter(r => r.total_ms != null).map(r => r.total_ms!)) };
}

export async function xuatSoDoThoiGianCsv(db: SQLite.SQLiteDatabase): Promise<string> {
  const rows = await db.getAllAsync<{ scanned_at: string; reason: string; accepted: number; verify_ms: number; total_ms: number | null }>(
    'SELECT scanned_at, reason, accepted, verify_ms, total_ms FROM events WHERE verify_ms IS NOT NULL ORDER BY scanned_at');
  return ['thoiDiemQuet,maLyDo,chapNhan,xacThucMs,tongMs',
    ...rows.map(r => [r.scanned_at, r.reason, r.accepted, r.verify_ms.toFixed(2), r.total_ms == null ? '' : r.total_ms.toFixed(2)].join(','))].join('\n');
}
