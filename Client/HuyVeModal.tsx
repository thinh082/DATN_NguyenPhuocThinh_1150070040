import React, { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, KeyboardAvoidingView, Modal, Platform, ScrollView, StyleSheet, Text, TextInput, TouchableOpacity, View } from 'react-native';
import { Icon } from './components/MobileUi';
import { ToastViewport } from './components/Toast';
import { Colors } from './constants/colors';
import { DieuKienHuyVe, huyVe, layDieuKienHuyVe, layYeuCauHoanTien, ThongTinHuyVe, VeDienTu, YeuCauHoanTien } from './services/veService';

const tien = (v: number) => v.toLocaleString('vi-VN') + ' đ';
const thongBaoLoi = (e: unknown, fallback: string) =>
  (e as { message?: string } | null)?.message || fallback;

function Sheet({ title, onClose, children }: React.PropsWithChildren<{ title: string; onClose: () => void }>) {
  return (
    <Modal visible transparent animationType="slide" onRequestClose={onClose}>
      <KeyboardAvoidingView style={styles.overlay} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
        <View style={styles.card} accessibilityViewIsModal>
          <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={styles.content}>
            <View style={styles.header}>
              <View style={styles.icon}><Icon name="wallet-outline" size={23} /></View>
              <Text accessibilityRole="header" style={styles.title}>{title}</Text>
              <TouchableOpacity accessibilityRole="button" accessibilityLabel="Đóng" style={styles.close} onPress={onClose}>
                <Icon name="close" color={Colors.textMuted} />
              </TouchableOpacity>
            </View>
            {children}
          </ScrollView>
        </View>
      </KeyboardAvoidingView>
      <ToastViewport />
    </Modal>
  );
}

function Action({ label, onPress, disabled, secondary }: { label: string; onPress: () => void; disabled?: boolean; secondary?: boolean }) {
  return (
    <TouchableOpacity accessibilityRole="button" accessibilityState={{ disabled }} disabled={disabled}
      onPress={onPress} style={[styles.button, secondary && styles.secondary, disabled && styles.disabled]}>
      <Text style={[styles.buttonText, secondary && styles.secondaryText]}>{label}</Text>
    </TouchableOpacity>
  );
}

const fields = [
  { key: 'nganHang', label: 'Ngân hàng', maxLength: 100, keyboardType: 'default' },
  { key: 'soTaiKhoan', label: 'Số tài khoản', maxLength: 20, keyboardType: 'number-pad' },
  { key: 'tenChuTaiKhoan', label: 'Tên chủ tài khoản', maxLength: 150, keyboardType: 'default' },
  { key: 'sdtLienHe', label: 'Số điện thoại liên hệ', maxLength: 15, keyboardType: 'phone-pad' },
  { key: 'lyDo', label: 'Lý do (tùy chọn)', maxLength: 500, keyboardType: 'default' },
] as const;

export function HuyVeModal({ ve, onClose, onSuccess }: { ve: VeDienTu; onClose: () => void; onSuccess: () => void }) {
  const [dieuKien, setDieuKien] = useState<DieuKienHuyVe | null>(null);
  const [loiTai, setLoiTai] = useState('');
  const [loiForm, setLoiForm] = useState('');
  const [lanTai, setLanTai] = useState(0);
  const [now, setNow] = useState(Date.now);
  const [xacNhan, setXacNhan] = useState(false);
  const [dangGui, setDangGui] = useState(false);
  const guiRef = useRef(false);
  const [form, setForm] = useState<ThongTinHuyVe>({
    nganHang: '', soTaiKhoan: '', tenChuTaiKhoan: '', sdtLienHe: '', lyDo: '',
  });

  useEffect(() => {
    let active = true;
    layDieuKienHuyVe(ve.maVe)
      .then((data) => { if (active) setDieuKien(data); })
      .catch((e) => { if (active) setLoiTai(thongBaoLoi(e, 'Không tải được điều kiện hủy vé.')); });
    return () => { active = false; };
  }, [ve.maVe, lanTai]);

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);

  const conLai = dieuKien ? Math.max(0, Math.ceil((Date.parse(dieuKien.hanHuyLuc) - now) / 1000)) : 0;
  const coTheHuy = !!dieuKien?.coTheHuy && conLai > 0;

  function yeuCauXacNhan() {
    const sdt = form.sdtLienHe.trim();
    if (!form.nganHang.trim() || !/\p{L}/u.test(form.tenChuTaiKhoan.trim()))
      return setLoiForm('Nhập ngân hàng và tên chủ tài khoản.');
    if (!/^[0-9]{6,20}$/.test(form.soTaiKhoan.trim()))
      return setLoiForm('Số tài khoản phải có từ 6 đến 20 chữ số.');
    if (!/^\+?[0-9]{8,15}$/.test(sdt) || sdt.length > 15)
      return setLoiForm('Nhập số điện thoại liên hệ hợp lệ.');
    setLoiForm('');
    setXacNhan(true);
  }

  // T5.01 [App] Gửi yêu cầu hủy vé
  async function gui() {
    if (!coTheHuy || guiRef.current) return;
    guiRef.current = true;
    setDangGui(true);
    try {
      await huyVe(ve.maVe, form);
      onSuccess();
    } catch (e) {
      setLoiForm(thongBaoLoi(e, 'Không gửi được yêu cầu hủy vé.'));
      setXacNhan(false);
    } finally {
      guiRef.current = false;
      setDangGui(false);
    }
  }

  return (
    <Sheet title="Hủy vé" onClose={() => { if (!guiRef.current) onClose(); }}>
      <Text style={styles.text}>{ve.tenTuyen}</Text>
      {!dieuKien && !loiTai && <ActivityIndicator accessibilityLabel="Đang kiểm tra điều kiện hủy" color={Colors.primary} />}
      {!!loiTai && <>
        <Text accessibilityLiveRegion="polite" style={styles.error}>{loiTai}</Text>
        <Action label="Thử lại" onPress={() => { setLoiTai(''); setLanTai(lanTai + 1); }} />
      </>}
      {dieuKien && <View style={styles.info}>
        <Text style={styles.text}>Đã trả {tien(dieuKien.soTienVe)}</Text>
        {dieuKien.phanTramHoan != null && <Text style={styles.text}>Tỷ lệ hoàn {dieuKien.phanTramHoan}%</Text>}
        {dieuKien.soTienHoan != null && <Text style={styles.amount}>Hoàn {tien(dieuKien.soTienHoan)}</Text>}
        {coTheHuy ? <Text style={styles.text}>Còn {Math.floor(conLai / 60)} phút {conLai % 60} giây để hủy</Text>
          : <Text accessibilityLiveRegion="polite" style={styles.error}>{dieuKien.lyDo ?? 'Đã hết thời hạn hủy vé.'}</Text>}
      </View>}
      {coTheHuy && !xacNhan && <>
        {fields.map(({ key, label, maxLength, keyboardType }) => (
          <View key={key} style={styles.field}>
            <Text style={styles.label}>{label}</Text>
            <TextInput accessibilityLabel={label} maxLength={maxLength} keyboardType={keyboardType}
              autoCorrect={false} value={form[key]} multiline={key === 'lyDo'}
              onChangeText={(value) => { setForm((prev) => ({ ...prev, [key]: value })); setLoiForm(''); }}
              style={styles.input} />
          </View>
        ))}
        {!!loiForm && <Text accessibilityLiveRegion="polite" style={styles.error}>{loiForm}</Text>}
        <Action label="Xác nhận hủy vé" onPress={yeuCauXacNhan} />
      </>}
      {xacNhan && (coTheHuy || dangGui) && <>
        <Text style={styles.label}>Vé sẽ mất hiệu lực ngay sau khi hủy. Thao tác này không thể hoàn tác.</Text>
        <Action label={dangGui ? 'Đang hủy vé…' : 'Đồng ý hủy vé'} onPress={() => void gui()} disabled={dangGui} />
        <Action label="Quay lại" onPress={() => setXacNhan(false)} disabled={dangGui} secondary />
      </>}
    </Sheet>
  );
}

const trangThaiHoan = { ChoHoanTien: 'Chờ hoàn tiền', DaHoanTien: 'Đã hoàn tiền', TuChoi: 'Từ chối' };

export function YeuCauHoanTienModal({ onClose }: { onClose: () => void }) {
  const [rows, setRows] = useState<YeuCauHoanTien[] | null>(null);
  const [loi, setLoi] = useState('');
  const [lanTai, setLanTai] = useState(0);

  useEffect(() => {
    let active = true;
    layYeuCauHoanTien().then((data) => { if (active) setRows(data); })
      .catch((e) => { if (active) setLoi(thongBaoLoi(e, 'Không tải được yêu cầu hoàn tiền.')); });
    return () => { active = false; };
  }, [lanTai]);

  return (
    <Sheet title="Yêu cầu hoàn tiền" onClose={onClose}>
      {!rows && !loi && <ActivityIndicator accessibilityLabel="Đang tải yêu cầu hoàn tiền" color={Colors.primary} />}
      {!!loi && <>
        <Text style={styles.error}>{loi}</Text>
        <Action label="Thử lại" onPress={() => { setLoi(''); setLanTai(lanTai + 1); }} />
      </>}
      {rows?.length === 0 && <Text style={styles.text}>Bạn chưa có yêu cầu hoàn tiền.</Text>}
      {rows?.map((row) => <View key={row.id} style={styles.info}>
        <Text style={styles.label}>#{row.id} · {trangThaiHoan[row.trangThai]}</Text>
        <Text style={styles.amount}>{tien(row.soTienHoan)}</Text>
        <Text style={styles.text}>{row.nganHang} · {row.soTaiKhoan}</Text>
        {row.maGiaoDichHoan && <Text style={styles.text}>Mã giao dịch {row.maGiaoDichHoan}</Text>}
        {row.trangThai === 'TuChoi' && row.ghiChuXuLy && <Text style={styles.text}>Lý do từ chối: {row.ghiChuXuLy}</Text>}
      </View>)}
    </Sheet>
  );
}

const styles = StyleSheet.create({
  overlay: { flex: 1, backgroundColor: Colors.scrim, justifyContent: 'flex-end', alignItems: 'center' },
  card: { width: '100%', maxWidth: 560, maxHeight: '94%', backgroundColor: Colors.surface, borderTopLeftRadius: 24, borderTopRightRadius: 24, overflow: 'hidden' },
  content: { padding: 16, paddingBottom: 36, gap: 12 },
  header: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  icon: { width: 44, height: 44, borderRadius: 12, backgroundColor: Colors.primaryLight, alignItems: 'center', justifyContent: 'center' },
  close: { width: 44, height: 44, alignItems: 'center', justifyContent: 'center' },
  title: { flex: 1, color: Colors.textPrimary, fontSize: 21, fontWeight: '800' },
  info: { backgroundColor: Colors.background, borderRadius: 16, padding: 14, gap: 6, borderWidth: 1, borderColor: Colors.border },
  text: { color: Colors.textSecondary, fontSize: 14 },
  amount: { color: Colors.primaryDark, fontSize: 21, fontWeight: '800' },
  field: { gap: 5 },
  label: { color: Colors.textPrimary, fontWeight: '700', fontSize: 14 },
  input: { minHeight: 44, borderWidth: 1, borderColor: Colors.border, borderRadius: 10, paddingVertical: 8, paddingHorizontal: 12, color: Colors.textPrimary, fontSize: 16 },
  button: { minHeight: 48, alignItems: 'center', justifyContent: 'center', backgroundColor: Colors.primary, borderRadius: 12, padding: 10 },
  buttonText: { color: Colors.white, fontWeight: '700' },
  secondary: { backgroundColor: Colors.background },
  secondaryText: { color: Colors.primaryDark },
  disabled: { opacity: 0.55 },
  error: { color: Colors.dangerText, fontSize: 14 },
});
