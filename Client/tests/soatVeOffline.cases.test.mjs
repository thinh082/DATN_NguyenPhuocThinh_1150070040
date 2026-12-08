import { test } from 'node:test';
import assert from 'node:assert/strict';
import { generateKeyPairSync, sign } from 'node:crypto';
import { generateSync } from 'otplib';
import { xacThucNgoaiTuyen } from '../services/soatVeOffline.mjs';

// Unit test tung ma ly do cua ham xacThucNgoaiTuyen (may soat ve khong co mang).
const { privateKey, publicKey } = generateKeyPairSync('ec', { namedCurve: 'prime256v1' });
const NOW = Date.UTC(2026, 11, 8, 3, 0, 15);
const MA_VE = '44444444-4444-4444-4444-444444444444';
const BI_MAT = Buffer.from('zyxwvutsrqzyxwvutsrqzyxwvutsrq12').toString('base64');
const KHOA = publicKey.export({ type: 'spki', format: 'der' }).toString('base64');

const otp = (t = NOW) => generateSync({ secret: new Uint8Array(Buffer.from(BI_MAT, 'base64')), algorithm: 'sha256', digits: 8, period: 30, epoch: Math.floor(t / 1000) });

function tao({ lv = 'VeLuot', tx = 1, v = 1, mv = MA_VE, tu = '2026-12-08T00:00:00Z', den = '2026-12-09T00:00:00Z', trangThai = 'HoatDong', goi = {} } = {}) {
  const signed = JSON.stringify({ v, mv, lv, tx, tu, den, mk: 'KEY1' });
  const chuKy = sign('sha256', Buffer.from(signed), { key: privateKey, dsaEncoding: 'ieee-p1363' }).toString('base64');
  const ve = { maVe: MA_VE, duLieuDaKy: Buffer.from(signed).toString('base64'), khoaCongKhai: KHOA, biMatTotp: BI_MAT, trangThai };
  const pack = { hetHanLuc: new Date(NOW + 3600000).toISOString(), tuyenXeId: 1, ves: [ve], ...goi };
  return { qr: (ma = otp()) => `SMARTBUS:v1:${MA_VE}:${ma}:${chuKy}`, pack, chuKy };
}

const ma = (qr, pack, daQuet = [], now = NOW) => xacThucNgoaiTuyen(qr, pack, daQuet, now).maLyDo;

test('TC: ve hop le tra ve HOP_LE, loai ve va buoc thoi gian', () => {
  const { qr, pack } = tao();
  const kq = xacThucNgoaiTuyen(qr(), pack, [], NOW);
  assert.equal(kq.hopLe, true);
  assert.equal(kq.maLyDo, 'HOP_LE');
  assert.equal(kq.maLoaiVe, 'VeLuot');
  assert.equal(kq.buocThoiGian, Math.floor(NOW / 30000));
});

test('TC: ma TOTP cua buoc lien ke (±30 giay) van hop le', () => {
  const { qr, pack } = tao();
  assert.equal(ma(qr(otp(NOW - 30000)), pack), 'HOP_LE');
  assert.equal(ma(qr(otp(NOW + 30000)), pack), 'HOP_LE');
});

test('TC: ma TOTP lech ±60 giay hoac sai bi tu choi SAI_TOTP', () => {
  const { qr, pack } = tao();
  assert.equal(ma(qr(otp(NOW - 60000)), pack), 'SAI_TOTP');
  assert.equal(ma(qr(otp(NOW + 60000)), pack), 'SAI_TOTP');
  assert.equal(ma(qr(otp() === '00000000' ? '11111111' : '00000000'), pack), 'SAI_TOTP');
});

test('TC: sai dinh dang QR bi tu choi QR_KHONG_HOP_LE', () => {
  const { qr, pack, chuKy } = tao();
  for (const sai of [
    null, 12345, '', 'x'.repeat(4097),
    qr().replace('SMARTBUS', 'SMARTBUX'), qr().replace(':v1:', ':v2:'),
    `SMARTBUS:v1:${MA_VE}:${otp()}`, `SMARTBUS:v1:khong-phai-guid:${otp()}:${chuKy}`,
    `SMARTBUS:v1:${MA_VE}:1234567:${chuKy}`, `SMARTBUS:v1:${MA_VE}:12a45678:${chuKy}`,
  ]) assert.equal(ma(sai, pack), 'QR_KHONG_HOP_LE', String(sai).slice(0, 40));
});

test('TC: goi soat ve het han bi tu choi GOI_HET_HAN', () => {
  const { qr, pack } = tao({ goi: { hetHanLuc: new Date(NOW - 1).toISOString() } });
  assert.equal(ma(qr(), pack), 'GOI_HET_HAN');
  assert.equal(ma(qr(), { ...pack, hetHanLuc: 'khong-phai-ngay' }), 'GOI_HET_HAN');
});

test('TC: ve khong co trong goi bi tu choi KHONG_CO_DU_LIEU', () => {
  const { qr, pack } = tao();
  assert.equal(ma(qr(), { ...pack, ves: [] }), 'KHONG_CO_DU_LIEU');
});

test('TC: ve bi khoa hoac thu hoi bi tu choi VE_BI_KHOA', () => {
  for (const trangThai of ['TamKhoa', 'ThuHoi']) {
    const { qr, pack } = tao({ trangThai });
    assert.equal(ma(qr(), pack), 'VE_BI_KHOA');
  }
});

test('TC: khoa cong khai hong bi tu choi SAI_CHU_KY', () => {
  const { qr, pack } = tao();
  assert.equal(ma(qr(), { ...pack, ves: [{ ...pack.ves[0], khoaCongKhai: Buffer.alloc(10).toString('base64') }] }), 'SAI_CHU_KY');
});

test('TC: du lieu ky sai phien ban hoac sai ma ve bi tu choi SAI_DU_LIEU', () => {
  const v2 = tao({ v: 2 });
  assert.equal(ma(v2.qr(), v2.pack), 'SAI_DU_LIEU');
  const khacMa = tao({ mv: '55555555-5555-5555-5555-555555555555' });
  assert.equal(ma(khacMa.qr(), khacMa.pack), 'SAI_DU_LIEU');
});

test('TC: ngoai thoi han ve bi tu choi VE_HET_HAN', () => {
  const truoc = tao({ tu: '2026-12-08T04:00:00Z' });
  assert.equal(ma(truoc.qr(), truoc.pack), 'VE_HET_HAN');
  const sau = tao({ den: '2026-12-08T03:00:00Z' });
  assert.equal(ma(sau.qr(), sau.pack), 'VE_HET_HAN');
});

test('TC: sai tuyen bi tu choi SAI_TUYEN; ve khong gan tuyen dung duoc moi tuyen', () => {
  const { qr, pack } = tao({ tx: 2 });
  assert.equal(ma(qr(), pack), 'SAI_TUYEN');
  const toanMang = tao({ tx: null, lv: 'VeThang' });
  assert.equal(ma(toanMang.qr(), { ...toanMang.pack, tuyenXeId: 99 }), 'HOP_LE');
});

test('TC: the mien phi tren tuyen tinh phi bi tu choi SAI_PHAM_VI', () => {
  const { qr, pack } = tao({ lv: 'TheMienPhi', tx: null, goi: { tuyenMienPhi: false } });
  assert.equal(ma(qr(), pack), 'SAI_PHAM_VI');
  assert.equal(ma(qr(), { ...pack, tuyenMienPhi: true }), 'HOP_LE');
});

test('TC: ve luot quet lan 2 bi tu choi DA_SU_DUNG', () => {
  const { qr, pack } = tao();
  assert.equal(ma(qr(), pack, [{ maVe: MA_VE, buocThoiGian: 1 }]), 'DA_SU_DUNG');
});

test('TC: ve thang chi chan quet lai trong cung buoc TOTP', () => {
  const { qr, pack } = tao({ lv: 'VeThang' });
  const buoc = Math.floor(NOW / 30000);
  assert.equal(ma(qr(), pack, [{ maVe: MA_VE, buocThoiGian: buoc }]), 'DA_SU_DUNG');
  assert.equal(ma(qr(), pack, [{ maVe: MA_VE, buocThoiGian: buoc - 100 }]), 'HOP_LE');
});

test('TC: the mien phi chi chan khi da quet tren cung chuyen', () => {
  const { qr, pack } = tao({ lv: 'TheMienPhi', tx: null, goi: { tuyenMienPhi: true } });
  assert.equal(ma(qr(), pack, [{ maVe: MA_VE, cungChuyen: true }]), 'DA_SU_DUNG');
  assert.equal(ma(qr(), pack, [{ maVe: MA_VE, cungChuyen: false }]), 'HOP_LE');
});
