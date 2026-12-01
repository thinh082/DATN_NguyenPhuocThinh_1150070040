import { View } from 'react-native';
import App from './App';
import { ToastViewport } from './components/Toast';

export default function Root() {
  return (
    <View style={{ flex: 1 }}>
      <App />
      <ToastViewport />
    </View>
  );
}
