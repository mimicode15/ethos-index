import { useEffect, useState } from 'react';
import { ActivityIndicator, Linking, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { getMethodology, Methodology } from '../src/api';
import { CONTACT_EMAIL } from '../src/config';
import { colors, fonts } from '../src/theme';

export default function MethodologyScreen() {
  const [m, setM] = useState<Methodology | null>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    getMethodology().then(setM).catch(() => setError(true));
  }, []);

  if (error) return <Text style={s.error}>Could not load the methodology.</Text>;
  if (!m) return <ActivityIndicator color={colors.teal} style={{ marginTop: 40 }} />;

  return (
    <ScrollView contentContainerStyle={{ padding: 20, paddingBottom: 48 }}>
      <Text style={s.title}>How we score</Text>
      <Text style={s.meta}>Methodology {m.version}</Text>
      <Text style={s.formula}>{m.formula}</Text>

      {m.pillars.map((p) => (
        <View key={p.key} style={s.card}>
          <Text style={s.pillarTitle}>{p.title} ({p.weight_pct}%)</Text>
          {p.items.map((i, idx) => (
            <View key={idx} style={s.itemRow}>
              <Text style={[s.body, { flex: 1 }]}>{i.label}</Text>
              <Text style={s.points}>{i.points}</Text>
            </View>
          ))}
          {p.penalty && <Text style={s.penalty}>{p.penalty}</Text>}
        </View>
      ))}

      <Text style={s.section}>Price tiers</Text>
      {m.tiers.map((t, i) => <Text key={i} style={s.body}>{t}</Text>)}

      <Text style={s.section}>Thrift bonus</Text>
      <Text style={s.body}>
        Buying secondhand adds {m.thrift_bonus} points, because it creates no new production demand.
        This is a design choice, not a measurement.
      </Text>

      <Text style={s.section}>Good to know</Text>
      {m.disclaimers.map((d, i) => <Text key={i} style={[s.body, { marginBottom: 8 }]}>{d}</Text>)}

      <Pressable onPress={() => Linking.openURL(`mailto:${CONTACT_EMAIL}?subject=Ethos%20Index%20feedback`)}>
        <Text style={s.link}>Contact us about a correction</Text>
      </Pressable>
    </ScrollView>
  );
}

const s = StyleSheet.create({
  title: { fontFamily: fonts.display, fontSize: 32, color: colors.brown },
  meta: { fontFamily: fonts.body, fontSize: 14, color: colors.muted, marginBottom: 12 },
  formula: { fontFamily: fonts.bold, fontSize: 17, color: colors.brown, marginBottom: 16 },
  card: { backgroundColor: colors.card, borderRadius: 16, padding: 14, borderWidth: 1, borderColor: colors.line, marginBottom: 12 },
  pillarTitle: { fontFamily: fonts.display, fontSize: 20, color: colors.teal, marginBottom: 8 },
  itemRow: { flexDirection: 'row', gap: 10, marginBottom: 6 },
  points: { fontFamily: fonts.bold, fontSize: 15, color: colors.brown },
  penalty: { fontFamily: fonts.body, fontSize: 14, color: colors.red, marginTop: 6 },
  section: { fontFamily: fonts.display, fontSize: 22, color: colors.brown, marginTop: 20, marginBottom: 8 },
  body: { fontFamily: fonts.body, fontSize: 15, color: colors.brown },
  link: { fontFamily: fonts.bold, fontSize: 16, color: colors.teal, textDecorationLine: 'underline', marginTop: 16 },
  error: { fontFamily: fonts.body, fontSize: 16, color: colors.red, padding: 24 },
});