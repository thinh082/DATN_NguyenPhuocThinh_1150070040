import React, { useEffect, useState } from 'react';
import { ActivityIndicator, Modal, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { Icon } from './components/MobileUi';
import { ToastViewport } from './components/Toast';
import { Colors } from './constants/colors';
import { layMocChang, tinhGiaChang, ChiTietGiaTuyen, GiaChang, ChangDaChon } from './services/veService';

export interface BieuGiaMuaVe {
  giaVeId: number;
  tuyenXeId: number;
  tenLoaiVe: string;
  tenTuyen: string;
  maTuyen?: string | null;
  coGiaChang?: boolean;
  giaGoc: number;
  giaThucThu: number;
  chieu?: string;
}

interface Props {
  bieuGia: BieuGiaMuaVe | null;
  onClose: () => void;
  onXacNhan: (chang?: ChangDaChon) => void;
}

const tien = (gia: number) => `${gia.toLocaleString('vi-VN')} đ`;

type TruongChon = 'chieu' | 'len' | 'xuong';

function Dropdown({ nhan, goiY, luaChon, giaTri, mo, voHieu = false, onToggle, onChon }: {
  nhan: string;
  goiY: string;
  luaChon: { id: number; ten: string }[];
  giaTri: number | null;
  mo: boolean;
  voHieu?: boolean;
  onToggle: () => void;
  onChon: (id: number) => void;
}) {
  const daChon = luaChon.find((muc) => muc.id === giaTri);
  return (
    <View style={styles.field}>
      <Text style={styles.label}>{nhan}</Text>
      <TouchableOpacity accessibilityRole="button" accessibilityLabel={nhan}
        accessibilityValue={{ text: daChon?.ten ?? goiY }}
        accessibilityState={{ expanded: mo, disabled: voHieu }}
        disabled={voHieu} onPress={onToggle}
        style={[styles.dropdownButton, mo && styles.selected, voHieu && styles.disabled]}>
        <Text style={[styles.dropdownText, !daChon && styles.placeholder]}>{daChon?.ten ?? goiY}</Text>
        <Icon name={mo ? 'chevron-up' : 'chevron-down'} size={18} color={Colors.textSecondary} />
      </TouchableOpacity>
      {mo && (
        <ScrollView nestedScrollEnabled style={styles.dropdownList}>
          {luaChon.map((muc) => {
            const checked = muc.id === giaTri;
            return (
              <TouchableOpacity key={muc.id} accessibilityRole="radio" accessibilityState={{ checked }}
                style={[styles.dropdownOption, checked && styles.selected]} onPress={() => onChon(muc.id)}>
                <Text style={styles.dropdownText}>{muc.ten}</Text>
                {checked && <Icon name="checkmark" size={18} color={Colors.primary} />}
              </TouchableOpacity>
            );
          })}
        </ScrollView>
      )}
    </View>
  );
}

export default function ChiTietMuaVeModal({ bieuGia, onClose, onXacNhan }: Props) {
  if (!bieuGia) return null;
  return (
    <Modal visible transparent animationType="slide" onRequestClose={onClose}>
      <NoiDung key={`${bieuGia.giaVeId}:${bieuGia.chieu ?? ''}`} bieuGia={bieuGia}
        onClose={onClose} onXacNhan={onXacNhan} />
      <ToastViewport />
    </Modal>
  );
}

function NoiDung({ bieuGia, onClose, onXacNhan }: Omit<Props, 'bieuGia'> & { bieuGia: BieuGiaMuaVe }) {
  const [chiTiet, setChiTiet] = useState<ChiTietGiaTuyen | null>(null);
  const [loTrinhId, setLoTrinhId] = useState<number | null>(null);
  const [truongMo, setTruongMo] = useState<TruongChon | null>(null);
  const [tu, setTu] = useState<number | null>(null);
  const [den, setDen] = useState<number | null>(null);
  const [gia, setGia] = useState<GiaChang | null>(null);
  const [loiTai, setLoiTai] = useState('');
  const [loiGia, setLoiGia] = useState('');
  const [lanThu, setLanThu] = useState(0);
  const [lanTinh, setLanTinh] = useState(0);

  // T8.01 [App] Tải danh sách trạm lên, trạm xuống của tuyến
  useEffect(() => {
    let huy = false;
    layMocChang(bieuGia.tuyenXeId)
      .then((res) => {
        if (huy) return;
        if (res.statusCode !== 200 || !res.data) throw new Error(res.message);
        const ds = res.data.loTrinhs;
        const chon = ds.find((lt) => lt.chieu === bieuGia.chieu)
          ?? ds.find((lt) => !bieuGia.coGiaChang || lt.moc.length >= 2)
          ?? ds[0];
        setChiTiet(res.data);
        setLoTrinhId(chon?.id ?? null);
      })
      .catch((e) => { if (!huy) setLoiTai(e?.message || 'Không tải được chi tiết tuyến.'); });
    return () => { huy = true; };
  }, [bieuGia, lanThu]);

  // T8.04 [App] Chọn trạm xong thì hỏi giá
  useEffect(() => {
    if (!bieuGia.coGiaChang || loTrinhId == null || tu == null || den == null) return;
    let huy = false;
    tinhGiaChang(bieuGia.giaVeId, loTrinhId, tu, den)
      .then((res) => {
        if (huy) return;
        if (res.statusCode !== 200 || !res.data) throw new Error(res.message);
        setGia(res.data);
      })
      .catch((e) => { if (!huy) setLoiGia(e?.message || 'Không tính được giá chặng.'); });
    return () => { huy = true; };
  }, [bieuGia, loTrinhId, tu, den, lanTinh]);

  const loTrinh = chiTiet?.loTrinhs.find((lt) => lt.id === loTrinhId);
  const moc = loTrinh?.moc ?? [];
  const tuyen = chiTiet?.tuyen;
  const maTuyen = tuyen?.maTuyen ?? bieuGia.maTuyen;
  const coGiaChang = !!bieuGia.coGiaChang;
  const giaHienTai = gia?.loTrinhId === loTrinhId && gia.tuThuTu === tu && gia.denThuTu === den ? gia : null;
  const muaDuoc = !coGiaChang || !!giaHienTai;

  const doiTruongMo = (truong: TruongChon) => setTruongMo((hienTai) => hienTai === truong ? null : truong);
  const xoaBaoGia = () => { setGia(null); setLoiGia(''); };

  return (
    <View style={styles.overlay}>
      <View style={styles.modalCard}>
        <ScrollView contentContainerStyle={styles.sheetContent}>
          <View style={styles.header}>
            <View style={styles.logo}><Icon name="bus-outline" size={23} /></View>
            <View style={{ flex: 1 }}>
              <Text accessibilityRole="header" style={styles.title}>{maTuyen ? `${maTuyen} · ` : ''}{tuyen?.tenTuyen ?? bieuGia.tenTuyen}</Text>
              <Text style={styles.sub}>{bieuGia.tenLoaiVe}</Text>
            </View>
            <TouchableOpacity accessibilityRole="button" accessibilityLabel="Đóng" style={styles.close} onPress={onClose}>
              <Icon name="close" color={Colors.textMuted} />
            </TouchableOpacity>
          </View>

          {tuyen && (
            <View style={styles.infoBox}>
              {tuyen.cuLyKm != null && <View style={styles.row}><Text style={styles.label}>Cự ly</Text><Text style={styles.value}>{tuyen.cuLyKm.toLocaleString('vi-VN')} km</Text></View>}
              <View style={styles.row}><Text style={styles.label}>Giờ hoạt động</Text><Text style={styles.value}>{tuyen.gioBatDau.slice(0, 5)} – {tuyen.gioKetThuc.slice(0, 5)}</Text></View>
              {coGiaChang && <Text style={styles.label}>Các mức giá lượt · {chiTiet.mucGia.map((m) => tien(m.giaGoc)).join(' / ')}</Text>}
            </View>
          )}

          {!chiTiet && !loiTai && <ActivityIndicator accessibilityLabel="Đang tải chi tiết tuyến" color={Colors.primary} />}
          {!!loiTai && (
            <>
              <Text accessibilityLiveRegion="polite" style={styles.sub}>{loiTai}</Text>
              <TouchableOpacity accessibilityRole="button" style={styles.retry}
                onPress={() => { setLoiTai(''); setLanThu(lanThu + 1); }}>
                <Text style={styles.retryText}>Tải lại chi tiết tuyến</Text>
              </TouchableOpacity>
            </>
          )}

          {!!chiTiet?.loTrinhs.length && (
            <Dropdown nhan="Chiều" goiY="Chọn chiều" giaTri={loTrinhId}
              mo={truongMo === 'chieu'} onToggle={() => doiTruongMo('chieu')}
              luaChon={chiTiet.loTrinhs.map((lt) => {
                const chieu = lt.chieu === 'Di' ? 'Đi' : lt.chieu === 'Ve' ? 'Về' : lt.chieu;
                const hanhTrinh = lt.moc.length
                  ? `${lt.moc[0].tenDiem} → ${lt.moc[lt.moc.length - 1].tenDiem}`
                  : lt.tenLoTrinh;
                return { id: lt.id, ten: `${chieu} · ${hanhTrinh}` };
              })}
              onChon={(id) => {
                setTruongMo(null);
                if (id === loTrinhId) return;
                setLoTrinhId(id);
                setTu(null);
                setDen(null);
                xoaBaoGia();
              }} />
          )}

          {coGiaChang && chiTiet && moc.length < 2 && <Text style={styles.sub}>Chiều này chưa có đủ mốc để chọn chặng.</Text>}
          {coGiaChang && moc.length >= 2 && (
            <>
              <Dropdown nhan="Điểm lên" goiY="Chọn điểm lên" giaTri={tu}
                mo={truongMo === 'len'} onToggle={() => doiTruongMo('len')}
                luaChon={moc.slice(0, -1).map((m) => ({ id: m.thuTu, ten: m.tenDiem }))}
                onChon={(id) => {
                  setTruongMo(null);
                  if (id === tu) return;
                  setTu(id);
                  setDen(null);
                  xoaBaoGia();
                }} />
              <Dropdown nhan="Điểm xuống" goiY={tu == null ? 'Chọn điểm lên trước' : 'Chọn điểm xuống'} giaTri={den}
                mo={truongMo === 'xuong'} voHieu={tu == null} onToggle={() => doiTruongMo('xuong')}
                luaChon={tu == null ? [] : moc.filter((m) => m.thuTu > tu).map((m) => ({ id: m.thuTu, ten: m.tenDiem }))}
                onChon={(id) => {
                  setTruongMo(null);
                  if (id === den) return;
                  setDen(id);
                  xoaBaoGia();
                }} />
            </>
          )}

          {coGiaChang && den != null && !giaHienTai && !loiGia && <ActivityIndicator accessibilityLabel="Đang tính giá chặng" color={Colors.primary} />}
          {!!loiGia && (
            <>
              <Text accessibilityLiveRegion="polite" style={styles.sub}>{loiGia}</Text>
              <TouchableOpacity accessibilityRole="button" style={styles.retry}
                onPress={() => { xoaBaoGia(); setLanTinh(lanTinh + 1); }}>
                <Text style={styles.retryText}>Tính lại giá</Text>
              </TouchableOpacity>
            </>
          )}
          {giaHienTai && (
            <View style={styles.infoBox}>
              <View style={styles.row}><Text style={styles.label}>Vùng lên → vùng xuống</Text><Text style={styles.value}>{giaHienTai.vungLen} → {giaHienTai.vungXuong}</Text></View>
              <View style={styles.row}><Text style={styles.label}>Giá chặng · Mức {giaHienTai.soVungDiQua}/{giaHienTai.soMucGia}</Text><Text style={styles.value}>{tien(giaHienTai.giaGoc)}</Text></View>
              {giaHienTai.soTienMienGiam > 0 && <View style={styles.row}><Text style={styles.label}>Miễn giảm</Text><Text style={styles.value}>−{tien(giaHienTai.soTienMienGiam)}</Text></View>}
              <View style={[styles.row, styles.total]}><Text style={styles.totalLabel}>Tạm tính</Text><Text style={styles.price}>{tien(giaHienTai.giaThucThu)}</Text></View>
            </View>
          )}
          {!coGiaChang && <View style={styles.infoBox}>
            <View style={styles.row}><Text style={styles.label}>Giá toàn tuyến</Text><Text style={styles.value}>{tien(bieuGia.giaGoc)}</Text></View>
            <View style={[styles.row, styles.total]}><Text style={styles.totalLabel}>Thực thu</Text><Text style={styles.price}>{tien(bieuGia.giaThucThu)}</Text></View>
          </View>}

          <TouchableOpacity accessibilityRole="button" style={[styles.btn, !muaDuoc && styles.disabled]}
            disabled={!muaDuoc} onPress={() => {
              if (!coGiaChang) onXacNhan();
              else if (giaHienTai) {
                const { loTrinhId, tuThuTu, denThuTu, tenTramLen, tenTramXuong } = giaHienTai;
                onXacNhan({ loTrinhId, tuThuTu, denThuTu, tenTramLen, tenTramXuong });
              }
            }}>
            <Text style={styles.btnText}>Mua vé</Text>
          </TouchableOpacity>
        </ScrollView>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  overlay: { flex: 1, backgroundColor: Colors.scrim, justifyContent: 'flex-end', alignItems: 'center' },
  modalCard: { width: '100%', maxWidth: 560, maxHeight: '94%', backgroundColor: Colors.surface, borderTopLeftRadius: 24, borderTopRightRadius: 24, overflow: 'hidden' },
  sheetContent: { padding: 16, paddingBottom: 48, gap: 12 },
  header: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  logo: { width: 44, height: 44, borderRadius: 12, backgroundColor: Colors.primaryLight, alignItems: 'center', justifyContent: 'center' },
  close: { minWidth: 44, minHeight: 44, alignItems: 'center', justifyContent: 'center' },
  title: { fontSize: 21, fontWeight: '800', color: Colors.textPrimary },
  sub: { color: Colors.textSecondary, fontSize: 13 },
  label: { color: Colors.textSecondary, fontSize: 14, fontWeight: '700', flexShrink: 1 },
  field: { gap: 6 },
  dropdownButton: { minHeight: 48, flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 12, paddingVertical: 10, borderWidth: 1, borderColor: Colors.border, borderRadius: 12, backgroundColor: Colors.background },
  dropdownText: { flex: 1, color: Colors.textPrimary, fontSize: 14 },
  placeholder: { color: Colors.textSecondary },
  dropdownList: { maxHeight: 192, borderWidth: 1, borderColor: Colors.border, borderRadius: 12 },
  dropdownOption: { minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 12, paddingVertical: 10, borderBottomWidth: StyleSheet.hairlineWidth, borderColor: Colors.border },
  selected: { backgroundColor: Colors.primaryLight, borderColor: Colors.primary },
  retry: { minHeight: 44, alignSelf: 'flex-start', justifyContent: 'center', paddingHorizontal: 8 },
  retryText: { color: Colors.primaryDark, fontWeight: '700' },
  infoBox: { backgroundColor: Colors.background, borderRadius: 16, padding: 14, gap: 10, borderWidth: 1, borderColor: Colors.border },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 12 },
  value: { fontSize: 14, fontWeight: '600', color: Colors.textPrimary, textAlign: 'right' },
  total: { marginTop: 4, paddingTop: 10, borderTopWidth: 1, borderColor: Colors.border },
  totalLabel: { flexShrink: 1, fontWeight: '700', color: Colors.textPrimary, fontSize: 15 },
  price: { fontSize: 22, fontWeight: '800', color: Colors.primary, textAlign: 'right' },
  btn: { minHeight: 48, padding: 10, borderRadius: 12, alignItems: 'center', justifyContent: 'center', backgroundColor: Colors.primary },
  btnText: { color: Colors.white, fontWeight: '700', fontSize: 14 },
  disabled: { opacity: 0.55 },
});
