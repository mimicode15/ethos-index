export const colors = {
  cream: '#FAF6F0',
  brown: '#3B2818',
  teal: '#1B6B68',
  red: '#8C2D2D',
  honey: '#9A6B1F',
  muted: '#7A6652',
  card: '#F3EBDD',
  line: '#E2D6C3',
  tealTint: '#DCEBE9',
  redTint: '#F2DEDD',
};

export const fonts = {
  display: 'Limelight_400Regular',
  body: 'Tinos_400Regular',
  bold: 'Tinos_700Bold',
};

export const scoreColor = (score: number) =>
  score >= 70 ? colors.teal : score >= 45 ? colors.honey : colors.red;

export const tierLabel = (tier: number) => '$'.repeat(tier);