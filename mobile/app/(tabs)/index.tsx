import { useRouter } from 'expo-router';
import { useEffect, useState } from 'react';
import { ActivityIndicator, FlatList, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Brand, searchBrands } from '../../src/api';
import { ScoreBadge, TierBadge } from '../../src/components';
import { colors, fonts } from '../../src/theme';

const CHIPS: { label: string; tier?: number }[] = [
  { label: 'All' }, { label: '$', tier: 1 }, { label: '$$', tier: 2 }, { label: '$$$', tier: 3 },
];

export default function SearchScreen() {
  const router = useRouter();
  const [query, setQuery] = useState('');
  const [tier, setTier] = useState<number | undefined>();
  const [brands, setBrands] = useState<Brand[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reload, setReload] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    const t = setTimeout(async () => {
      try {
        const data = await searchBrands(query, tier);
        if (!cancelled) setBrands(data);
      } catch {
        if (!cancelled) setError('Cannot reach the Ethos API. Is the backend running, and is your phone on the same Wi-Fi?');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }, 250);
    return () => { cancelled = true; clearTimeout(t); };
  }, [query, tier, reload]);

  return (
    <SafeAreaView style={s.screen} edges={['top']}>
      <View style={s.header}>
        <Text style={s.title}>Ethos Index</Text>
        <Text style={s.tagline}>Scan the tag. Know the story.</Text>
        <Pressable onPress={() => router.push('/methodology')}>
          <Text style={s.how}>How we score</Text>
        </Pressable>
      </View>
      <TextInput
        style={s.input}
        placeholder="Search brands"
        placeholderTextColor={colors.muted}
        value={query}
        onChangeText={setQuery}
        autoCorrect={false}
      />
      <View style={s.chips}>
        {CHIPS.map((c) => {
          const active = tier === c.tier;
          return (
            <Pressable key={c.label} onPress={() => setTier(c.tier)}
              style={[s.chip, active && { backgroundColor: colors.teal, borderColor: colors.teal }]}>
              <Text style={[s.chipText, active && { color: colors.cream }]}>{c.label}</Text>
            </Pressable>
          );
        })}
      </View>

      {loading ? (
        <ActivityIndicator color={colors.teal} style={{ marginTop: 32 }} />
      ) : error ? (
        <View style={s.center}>
          <Text style={s.errorText}>{error}</Text>
          <Pressable style={s.retry} onPress={() => setReload((n) => n + 1)}>
            <Text style={s.retryText}>Try again</Text>
          </Pressable>
        </View>
      ) : (
        <FlatList
          data={brands}
          keyExtractor={(b) => String(b.id)}
          keyboardShouldPersistTaps="handled"
          contentContainerStyle={{ padding: 16, gap: 12 }}
          ListEmptyComponent={<Text style={s.empty}>No brands match that search.</Text>}
          renderItem={({ item }) => (
            <Pressable style={s.card} onPress={() => router.push(`/brand/${item.id}`)}>
              <ScoreBadge score={item.ethos_score} />
              <View style={{ flex: 1 }}>
                <Text style={s.brandName}>{item.name}</Text>
                <Text style={s.meta}>{item.category}</Text>
              </View>
              <TierBadge tier={item.affordability_tier} />
            </Pressable>
          )}
        />
      )}
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.cream },
  header: { paddingHorizontal: 16, paddingTop: 8 },
  title: { fontFamily: fonts.display, fontSize: 34, color: colors.brown },
  tagline: { fontFamily: fonts.body, fontSize: 16, color: colors.muted },
  how: { fontFamily: fonts.bold, fontSize: 15, color: colors.teal, textDecorationLine: 'underline', marginTop: 6 },
  input: {
    margin: 16, marginBottom: 8, backgroundColor: colors.card, borderRadius: 12,
    paddingHorizontal: 14, paddingVertical: 12, fontFamily: fonts.body, fontSize: 17, color: colors.brown,
    borderWidth: 1, borderColor: colors.line,
  },
  chips: { flexDirection: 'row', gap: 8, paddingHorizontal: 16 },
  chip: { borderWidth: 1, borderColor: colors.brown, borderRadius: 999, paddingHorizontal: 16, paddingVertical: 6 },
  chipText: { fontFamily: fonts.bold, fontSize: 15, color: colors.brown },
  card: {
    flexDirection: 'row', alignItems: 'center', gap: 14, backgroundColor: colors.card,
    borderRadius: 16, padding: 14, borderWidth: 1, borderColor: colors.line,
  },
  brandName: { fontFamily: fonts.bold, fontSize: 18, color: colors.brown },
  meta: { fontFamily: fonts.body, fontSize: 14, color: colors.muted },
  center: { padding: 24, alignItems: 'center', gap: 12 },
  errorText: { fontFamily: fonts.body, fontSize: 16, color: colors.red, textAlign: 'center' },
  retry: { backgroundColor: colors.teal, borderRadius: 999, paddingHorizontal: 20, paddingVertical: 10 },
  retryText: { fontFamily: fonts.bold, color: colors.cream, fontSize: 16 },
  empty: { fontFamily: fonts.body, fontSize: 16, color: colors.muted, textAlign: 'center', marginTop: 24 },
});