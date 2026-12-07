import type { ComponentProps } from 'react';
import { Platform, StatusBar } from 'react-native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { Colors } from '../constants/colors';

export const headerInset = Platform.select({ android: StatusBar.currentHeight ?? 24, ios: 54, default: 16 });
export const footerInset = Platform.select({ android: 48, ios: 34, default: 0 });

export type IconName = ComponentProps<typeof Ionicons>['name'];

export function Icon({ name, color = Colors.primary, size = 20 }: { name: IconName; color?: string; size?: number }) {
  return <Ionicons name={name} color={color} size={size} accessible={false} importantForAccessibility="no" />;
}
