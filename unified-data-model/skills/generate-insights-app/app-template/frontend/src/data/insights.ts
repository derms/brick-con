export interface SupportingDataPoint {
  label: string;
  value: string;
}

export interface ChartDataPoint {
  name: string;
  value: number;
  [key: string]: string | number;
}

export interface Insight {
  id: string;
  title: string;
  icon: string;
  summary: string;
  key_metric: string;
  key_metric_label: string;
  supporting_data: SupportingDataPoint[];
  chart_data: ChartDataPoint[];
  chart_type: "bar" | "line" | "pie" | "area";
}

export interface HeroMetric {
  label: string;
  value: string;
  change?: string;
  trend?: "up" | "down" | "neutral";
}

export interface InsightsData {
  hero_metrics: HeroMetric[];
  insights: Insight[];
  generated_at: string;
  data_model: string;
}

// Placeholder data - replaced at build time with actual Genie research results
export const placeholderData: InsightsData = {
  hero_metrics: [
    { label: "Total Revenue", value: "$12.4M", change: "+14%", trend: "up" },
    { label: "Active Customers", value: "8,432", change: "+7%", trend: "up" },
    { label: "Avg Order Value", value: "$284", change: "+3%", trend: "up" },
    { label: "Data Sources", value: "4", trend: "neutral" },
  ],
  insights: [],
  generated_at: new Date().toISOString(),
  data_model: "Unified Data Model",
};
