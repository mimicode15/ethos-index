const BASE = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000';

export type Source = {
  pillar: string;
  item: string;
  claim_summary: string;
  source_url: string;
  accessed_on: string;
};

export type Brand = {
  id: number;
  name: string;
  ethos_score: number;
  labor_score: number;
  material_score: number;
  transparency_score: number;
  affordability_tier: number;
  tier_note: string;
  category: string;
  website: string;
  summary_notes: string;
  confidence_label: string;
  methodology_version: string;
  reviewed_on: string;
  thrifted_score: number;
  sources?: Source[];
};

export type ResaleLinks = { depop: string; poshmark: string; ebay: string };

export type Methodology = {
  version: string;
  formula: string;
  pillars: {
    key: string;
    title: string;
    weight_pct: number;
    items: { label: string; points: number }[];
    penalty: string | null;
  }[];
  tiers: string[];
  thrift_bonus: number;
  disclaimers: string[];
};

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res.json();
}

export const searchBrands = (query: string, tier?: number) =>
  get<Brand[]>(`/brands?query=${encodeURIComponent(query)}${tier ? `&tier=${tier}` : ''}`);
export const getBrand = (id: string) => get<Brand>(`/brands/${id}`);
export const getAlternatives = (id: string) => get<Brand[]>(`/brands/${id}/alternatives`);
export const getResaleLinks = (brand: string) =>
  get<ResaleLinks>(`/resale-links?brand=${encodeURIComponent(brand)}`);
export const getMethodology = () => get<Methodology>('/methodology');