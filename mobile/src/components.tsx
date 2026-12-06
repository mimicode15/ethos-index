import { StyleSheet, Text, View } from 'react-native';
import { colors, fonts, scoreColor, tierLabel } from './theme';

export function ScoreBadge({ score, size = 56 }: { score: number; size?: number }) {
  const c = scoreColor(score);
  return (
    <View style={{
      width: size, height: size, borderRadius: size / 2, borderWidth: 2,
      borderColor: c, alignItems: 'center', justifyContent: 'center',
    }}>
      <Text style={{ fontFamily: fonts.display, fontSize: size * 0.4, color: c }}>{score}</Text>
    </View>
  );
}

export function PillarBar({ label, value }: { label: string; value: number }) {
  return (
    <View style={{ marginBottom: 12 }}>
      <View style={s.row}>
        <Text style={s.pillarLabel}>{label}</Text>
        <Text style={s.pillarLabel}>{value}</Text>
      </View>
      <View style={s.track}>
        <View style={{ width: `${value}%`, height: 8, borderRadius: 4, backgroundColor: scoreColor(value) }} />
      </View>
    </View>
  );
}

export function TierBadge({ tier }: { tier: number }) {
  return (
    <View style={s.tier}>
      <Text style={s.tierText}>{tierLabel(tier)}</Text>
    </View>
  );
}

export function CircularWin() {
  return (
    <View style={s.win}>
      <Text style={s.winText}>✦ Circular Win</Text>
    </View>
  );
}

export function ComingSoon({ title, note }: { title: string; note: string }) {
  return (
    <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', padding: 32 }}>
      <Text style={{ fontFamily: fonts.display, fontSize: 28, color: colors.brown }}>{title}</Text>
      <Text style={{ fontFamily: fonts.body, fontSize: 16, color: colors.muted, textAlign: 'center', marginTop: 8 }}>
        {note}
      </Text>
    </View>
  );
}

const s = StyleSheet.create({
  row: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 4 },
  pillarLabel: { fontFamily: fonts.body, fontSize: 15, color: colors.brown },
  track: { height: 8, borderRadius: 4, backgroundColor: colors.line },
  tier: { borderWidth: 1, borderColor: colors.brown, borderRadius: 6, paddingHorizontal: 8, paddingVertical: 2 },
  tierText: { fontFamily: fonts.bold, fontSize: 14, color: colors.brown },
  win: { backgroundColor: colors.tealTint, borderRadius: 999, paddingHorizontal: 12, paddingVertical: 6, alignSelf: 'flex-start' },
  winText: { fontFamily: fonts.bold, fontSize: 14, color: colors.teal },
});