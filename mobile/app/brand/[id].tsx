import { useLocalSearchParams, useRouter } from 'expo-router';
import { useEffect, useState } from 'react';
import { ActivityIndicator, Linking, Pressable, ScrollView, StyleSheet, Switch, Text, View } from 'react-native';
import { Brand, getAlternatives, getBrand, getResaleLinks, ResaleLinks } from '../../src/api';
import { CircularWin, PillarBar, ScoreBadge, TierBadge } from '../../src/components';
import { colors, fonts } from '../../src/theme';

export default function BrandScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const [brand, setBrand] = useState<Brand | null>(null);
  const [alts, setAlts] = useState<Brand[]>([]);
  const [links, setLinks] = useState<ResaleLinks | null>(null);
  const [thrifted, setThrifted] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setBrand(null);
    setThrifted(false);
    (async () => {
      try {
        const b = await getBrand(id);
        const [a, l] = await Promise.all([getAlternatives(id), getResaleLinks(b.name)]);
        if (!cancelled) { setBrand(b); setAlts(a); setLinks(l); }
      } catch {
        if (!cancelled) setError("Couldn't load this brand.");
      }
    })();
    return () => { cancelled = true; };
  }, [id]);

  if (error) return <Text style={s.error}>{error}</Text>;
  if (!brand) return <ActivityIndicator color={colors.teal} style={{ marginTop: 40 }} />;

  const score = thrifted ? brand.thrifted_score : brand.ethos_score;

  return (
    <ScrollView contentContainerStyle={{ padding: 20, paddingBottom: 48 }}>
      <Text style={s.name}>{brand.name}</Text>
      <View style={s.topRow}>
        <ScoreBadge score={score} size={84} />
        <View style={{ gap: 8, flex: 1 }}>
          <TierBadge tier={brand.affordability_tier} />
          <Text style={s.meta}>{brand.category}</Text>
          {thrifted && <CircularWin />}
        </View>
      </View>

      <View style={s.toggleRow}>
        <View style={{ flex: 1 }}>
          <Text style={s.toggleTitle}>{thrifted ? 'Thrifted / secondhand' : 'Bought new'}</Text>
          <Text style={s.meta}>Extending a garment's life beats buying new.</Text>
        </View>
        <Switch value={thrifted} onValueChange={setThrifted}
          trackColor={{ false: colors.line, true: colors.teal }} thumbColor={colors.cream} />
      </View>

      <Text style={s.section}>The three pillars</Text>
      <PillarBar label="Labor & Wages" value={brand.labor_score} />
      <PillarBar label="Material Sustainability" value={brand.material_score} />
      <PillarBar label="Environmental Transparency" value={brand.transparency_score} />

      <Text style={s.note}>
        {brand.confidence_label} · Methodology {brand.methodology_version}. Scores are an educational
        guide based on public information, not a certification.
      </Text>

      {alts.length > 0 && (
        <>
          <Text style={s.section}>Better picks, same or lower price</Text>
          {alts.map((a) => (
            <Pressable key={a.id} style={s.alt} onPress={() => router.push(`/brand/${a.id}`)}>
              <ScoreBadge score={a.ethos_score} size={44} />
              <Text style={[s.altName, { flex: 1 }]}>{a.name}</Text>
              <TierBadge tier={a.affordability_tier} />
            </Pressable>
          ))}
        </>
      )}

      {links && (
        <>
          <Text style={s.section}>Find it secondhand</Text>
          <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
            {(['depop', 'poshmark', 'ebay'] as const).map((k) => (
              <Pressable key={k} style={s.linkBtn} onPress={() => Linking.openURL(links[k])}>
                <Text style={s.linkText}>{k === 'ebay' ? 'eBay' : k[0].toUpperCase() + k.slice(1)}</Text>
              </Pressable>
            ))}
          </View>
        </>
      )}

      {brand.sources && brand.sources.length > 0 && (
        <>
          <Text style={s.section}>Sources</Text>
          {brand.sources.map((src, i) => (
            <Pressable key={i} onPress={() => Linking.openURL(src.source_url)}>
              <Text style={s.source}>{src.claim_summary}</Text>
            </Pressable>
          ))}
        </>
      )}
    </ScrollView>
  );
}

const s = StyleSheet.create({
  name: { fontFamily: fonts.display, fontSize: 32, color: colors.brown, marginBottom: 12 },
  topRow: { flexDirection: 'row', alignItems: 'center', gap: 16, marginBottom: 20 },
  meta: { fontFamily: fonts.body, fontSize: 15, color: colors.muted },
  toggleRow: {
    flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: colors.card,
    borderRadius: 16, padding: 14, borderWidth: 1, borderColor: colors.line, marginBottom: 8,
  },
  toggleTitle: { fontFamily: fonts.bold, fontSize: 17, color: colors.brown },
  section: { fontFamily: fonts.display, fontSize: 22, color: colors.brown, marginTop: 24, marginBottom: 12 },
  note: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, marginTop: 4 },
  alt: {
    flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: colors.card,
    borderRadius: 14, padding: 12, borderWidth: 1, borderColor: colors.line, marginBottom: 8,
  },
  altName: { fontFamily: fonts.bold, fontSize: 17, color: colors.brown },
  linkBtn: { backgroundColor: colors.teal, borderRadius: 999, paddingHorizontal: 18, paddingVertical: 10 },
  linkText: { fontFamily: fonts.bold, fontSize: 15, color: colors.cream },
  source: { fontFamily: fonts.body, fontSize: 15, color: colors.teal, textDecorationLine: 'underline', marginBottom: 6 },
  error: { fontFamily: fonts.body, fontSize: 16, color: colors.red, padding: 24 },
});