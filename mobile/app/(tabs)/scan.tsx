import { SafeAreaView } from 'react-native-safe-area-context';
import { ComingSoon } from '../../src/components';

export default function Scan() {
  return <SafeAreaView style={{ flex: 1 }}><ComingSoon title="Scan" note="Tag scanner arrives on Day 6." /></SafeAreaView>;
}