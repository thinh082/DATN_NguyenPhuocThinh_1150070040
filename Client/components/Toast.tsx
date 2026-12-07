import { useSyncExternalStore, type JSX } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { Colors } from '../constants/colors';
import { dismissToast, getToasts, subscribe, type ToastType } from '../services/toastStore.mjs';
import { headerInset, Icon, type IconName } from './MobilePrimitives';

export { showToast, type ToastType } from '../services/toastStore.mjs';

const appearance: Record<ToastType, { backgroundColor: string; color: string; borderColor: string; icon: IconName }> = {
  success: { backgroundColor: Colors.successSurface, color: Colors.successText, borderColor: Colors.success, icon: 'checkmark-circle-outline' },
  warning: { backgroundColor: Colors.warningSurface, color: Colors.warningText, borderColor: Colors.warning, icon: 'warning-outline' },
  error: { backgroundColor: Colors.dangerSurface, color: Colors.dangerText, borderColor: Colors.danger, icon: 'alert-circle-outline' },
};

export function ToastViewport(): JSX.Element {
  const toasts = useSyncExternalStore(subscribe, getToasts, getToasts);

  return (
    <View pointerEvents="box-none" style={styles.viewport}>
      {toasts.map(({ id, message, type }) => {
        const { backgroundColor, color, borderColor, icon } = appearance[type];
        return (
          <Pressable
            key={id}
            accessibilityRole="alert"
            accessibilityLiveRegion="polite"
            onPress={() => dismissToast(id)}
            style={[styles.toast, { backgroundColor, borderColor }]}
          >
            <Icon name={icon} color={color} />
            <Text style={[styles.message, { color }]}>{message}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  viewport: { position: 'absolute', top: headerInset + 8, left: 16, right: 16, zIndex: 1000, elevation: 10, gap: 8 },
  toast: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    padding: 12,
    borderRadius: 12,
    borderLeftWidth: 4,
    elevation: 2,
    shadowColor: Colors.textPrimary,
    shadowOpacity: 0.12,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 3 },
  },
  message: { flex: 1, fontSize: 14, fontWeight: '600' },
});
