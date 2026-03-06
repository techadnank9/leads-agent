export type Lead = {
  name: string;
  website?: string;
  email?: string;
  phone?: string;
  address?: string;
  has_reviews?: boolean;
  size_estimate?: string;
  linkedin_url?: string;
  instagram_url?: string;
  social_gap_signal?: string;
  score: number;
  outreach_email?: string;
};

export type LeadsResponse = {
  leads: Lead[];
};

export type MetricsResponse = {
  leads_generated: number;
  transactions: number;
  revenue: number;
  buyers: number;
};
