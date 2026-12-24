import React, { useEffect, useRef, useState } from 'react';
import {
  Modal,
  ScrollView,
  View,
    Text,
    TouchableOpacity,
    StyleSheet,
    ActivityIndicator,
    Linking,
} from 'react-native';
import * as Crypto from 'expo-crypto';
import { Icon } from './components/MobileUi';
import { showToast, ToastViewport } from './components/Toast';
import { Colors } from './constants/colors';
import { thanhToanGiaLap, taoUrlVnPay, layTrangThaiThanhToan } from './services/veService';

export interface DonHangThanhToan {
    donHangId: number;
    maDonHang: string;
    phaiThanhToan: number;
    tenLoaiVe?: string;
    tenTuyen?: string;
}

interface Props {
    visible: boolean;
    donHang: DonHangThanhToan | null;
    onClose: () => void;
    onSuccess: () => void;
}

export default function ThanhToanMoPhongModal({ visible, donHang, onClose, onSuccess }: Props) {
    const [requestId, setRequestId] = useState<string>('');
    const [dangXuLy, setDangXuLy] = useState(false);
    const [choVnPay, setChoVnPay] = useState(false);
    const onSuccessRef = useRef(onSuccess);
    onSuccessRef.current = onSuccess;

    useEffect(() => {
      if (visible && donHang) {
        setRequestId(Crypto.randomUUID());
      }
      if (!visible) setChoVnPay(false);
    }, [visible, donHang]);

    // Sau khi mo trang VNPAY, hoi trang thai don moi 3 giay; ve chi duoc phat hanh khi may chu nhan IPN hop le.
    useEffect(() => {
      if (!visible || !donHang || !choVnPay) return;
      let dung = false;
      const kiemTra = async () => {
        try {
          const res = await layTrangThaiThanhToan(donHang.donHangId);
          if (dung || res.statusCode !== 200) return;
          if (res.data.trangThaiDonHang === 'DaThanhToan') {
            dung = true;
            setChoVnPay(false);
            showToast('Thanh toán VNPAY thành công! Vé đã được phát hành vào ví.', 'success');
            onSuccessRef.current();
          } else if (res.data.trangThaiThanhToan === 'ThatBai') {
            setChoVnPay(false);
            showToast('Giao dịch VNPAY không thành công. Bạn có thể thử lại.', 'error');
          }
        } catch {
          /* thu lai o lan hoi sau */
        }
      };
      const id = setInterval(kiemTra, 3000);
      return () => { dung = true; clearInterval(id); };
    }, [visible, donHang, choVnPay]);

    if (!donHang) return null;

    // T4.07 [App] Mở trang VNPAY
    const moVnPay = async () => {
      try {
        setDangXuLy(true);
        const res = await taoUrlVnPay(donHang.donHangId);
        if (res.statusCode !== 200) {
          showToast(res.message || 'Không tạo được liên kết VNPAY', 'error');
          return;
        }
        await Linking.openURL(res.data.url);
        setChoVnPay(true);
      } catch (e: any) {
        showToast(e.message || 'Không mở được cổng VNPAY', 'error');
      } finally {
        setDangXuLy(false);
      }
    };

    // T4.04 [App] Thanh toán mô phỏng
    const xuLyKetQua = async (ketQua: 'ThanhCong' | 'ThatBai' | 'Huy') => {
      try {
        setDangXuLy(true);
        const reqId = requestId || Crypto.randomUUID();
        const res = await thanhToanGiaLap({
          donHangId: donHang.donHangId,
          requestId: reqId,
          ketQua,
        });

        if (res.statusCode === 200) {
          if (ketQua === 'ThanhCong') {
            showToast('Thanh toán thành công! Hệ thống đã ký số và phát hành vé vào ví.', 'success');
            onSuccess();
          } else if (ketQua === 'ThatBai') {
            showToast('Giao dịch thất bại. Bạn có thể chọn Thử lại hoặc Hủy đơn.', 'error');
          } else {
            showToast('Đơn hàng đã được hủy.', 'warning');
            onClose();
          }
        } else {
          showToast(res.message || 'Xử lý thất bại', 'error');
        }
      } catch (e: any) {
        showToast(e.message || 'Lỗi khi gửi yêu cầu thanh toán', 'error');
      } finally {
        setDangXuLy(false);
      }
    };

    return (
      <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
        <View style={styles.overlay}>
          <View style={styles.modalCard}>
            <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={styles.sheetContent}>
            <View style={styles.header}>
              <View style={styles.logo}><Icon name="wallet-outline" size={23} /></View>
              <Text accessibilityRole="header" style={styles.title}>Thanh toán</Text>
            </View>

            <View style={styles.infoBox}>
              <View style={styles.row}>
                <Text style={styles.label}>Mã đơn hàng:</Text>
                <Text style={styles.value} numberOfLines={1}>{donHang.maDonHang}</Text>
              </View>
              {donHang.tenLoaiVe && (
                <View style={styles.row}>
                  <Text style={styles.label}>Loại vé:</Text>
                  <Text style={styles.value}>{donHang.tenLoaiVe}</Text>
                </View>
              )}
              {donHang.tenTuyen && (
                <View style={styles.row}>
                  <Text style={styles.label}>Tuyến áp dụng:</Text>
                  <Text style={styles.value}>{donHang.tenTuyen}</Text>
                </View>
              )}
              <View style={[styles.row, styles.total]}>
                <Text style={styles.totalLabel}>Tổng thanh toán</Text>
                <Text style={styles.price}>{donHang.phaiThanhToan.toLocaleString('vi-VN')} đ</Text>
              </View>
            </View>


            {dangXuLy && <ActivityIndicator color={Colors.primary} style={{ marginVertical: 8 }} />}

            {choVnPay && (
              <Text style={styles.label}>Đang chờ xác nhận từ VNPAY… Hoàn tất thanh toán trên trang VNPAY rồi quay lại ứng dụng.</Text>
            )}

            <View style={styles.actions}>
              <TouchableOpacity
                accessibilityRole="button"
                style={[styles.btn, styles.btnVnPay, dangXuLy && styles.disabled]}
                disabled={dangXuLy}
                onPress={moVnPay}
              >
                <Icon name="card-outline" color={Colors.white} size={18} />
                <Text style={styles.btnText}>Thanh toán qua VNPAY</Text>
              </TouchableOpacity>

              <TouchableOpacity
                accessibilityRole="button"
                style={[styles.btn, styles.btnSuccess, dangXuLy && styles.disabled]}
                disabled={dangXuLy}
                onPress={() => xuLyKetQua('ThanhCong')}
              >
                <Icon name="checkmark-circle-outline" color={Colors.white} size={18} />
                <Text style={styles.btnText}>Thanh toán</Text>
              </TouchableOpacity>

              <TouchableOpacity
                accessibilityRole="button"
                style={[styles.btn, styles.btnCancel, dangXuLy && styles.disabled]}
                disabled={dangXuLy}
                onPress={() => xuLyKetQua('Huy')}
              >
                <Text style={[styles.btnText, { color: Colors.textSecondary }]}>Hủy đơn hàng</Text>
              </TouchableOpacity>
            </View>
          </ScrollView>
        </View>
      </View>
      <ToastViewport />
    </Modal>
  );
}

const styles = StyleSheet.create({
  overlay: { flex: 1, backgroundColor: Colors.scrim, justifyContent: 'flex-end', alignItems: 'center' },
  modalCard: { width: '100%', maxWidth: 560, maxHeight: '94%', backgroundColor: Colors.surface, borderTopLeftRadius: 24, borderTopRightRadius: 24, overflow: 'hidden' },
  sheetContent: { padding: 16, paddingBottom: 48, gap: 12 },
  header: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  logo: { width: 44, height: 44, borderRadius: 12, backgroundColor: Colors.primaryLight, alignItems: 'center', justifyContent: 'center' },
  title: { flex: 1, fontSize: 21, fontWeight: '800', color: Colors.textPrimary },
  infoBox: { backgroundColor: Colors.background, borderRadius: 16, padding: 14, gap: 10, borderWidth: 1, borderColor: Colors.border },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 12 },
  label: { color: Colors.textSecondary, fontSize: 14, flexShrink: 1 },
  value: { fontSize: 14, fontWeight: '600', color: Colors.textPrimary, maxWidth: '60%', textAlign: 'right' },
  total: { marginTop: 4, paddingTop: 10, borderTopWidth: 1, borderColor: Colors.border },
  totalLabel: { flexShrink: 1, fontWeight: '700', color: Colors.textPrimary, fontSize: 15 },
  price: { fontSize: 22, fontWeight: '800', color: Colors.primary, textAlign: 'right' },
  actions: { gap: 8 },
  btn: { minHeight: 48, flexDirection: 'row', gap: 8, padding: 10, borderRadius: 12, alignItems: 'center', justifyContent: 'center' },
  btnSuccess: { backgroundColor: Colors.primary },
  btnVnPay: { backgroundColor: '#005BAA' },
  btnCancel: { borderWidth: 1, borderColor: Colors.border },
  btnText: { color: Colors.white, fontWeight: '700', fontSize: 14, textAlign: 'center', flexShrink: 1 },
  disabled: { opacity: 0.55 },
});
