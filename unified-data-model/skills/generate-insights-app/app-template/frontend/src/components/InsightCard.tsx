import {
  TrendingDown,
  TrendingUp,
  Users,
  Award,
  Calendar,
  AlertTriangle,
  Globe,
  Heart,
  Zap,
  BarChart2,
  LucideIcon,
} from "lucide-react";
import DataViz from "./DataViz";
import { Insight } from "../data/insights";

const iconMap: Record<string, LucideIcon> = {
  TrendingDown,
  TrendingUp,
  Users,
  Award,
  Calendar,
  AlertTriangle,
  Globe,
  Heart,
  Zap,
  BarChart2,
};

interface Props {
  insight: Insight;
  variant?: "default" | "featured";
}

export default function InsightCard({ insight, variant = "default" }: Props) {
  const Icon = iconMap[insight.icon] || BarChart2;
  const isFeatured = variant === "featured";

  return (
    <div
      className={`card-glow rounded-2xl border transition-all duration-300 ${
        isFeatured
          ? "bg-gradient-to-br from-navy-800 to-navy-900 border-accent-blue/20 p-8"
          : "bg-navy-800/50 border-navy-700/50 p-6"
      }`}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div className="flex items-center gap-3">
          <div
            className={`rounded-xl flex items-center justify-center ${
              isFeatured
                ? "w-12 h-12 bg-accent-blue/10"
                : "w-10 h-10 bg-navy-700/50"
            }`}
          >
            <Icon
              className={`${isFeatured ? "w-6 h-6 text-accent-blue" : "w-5 h-5 text-gray-400"}`}
            />
          </div>
          <h3
            className={`font-semibold text-white ${isFeatured ? "text-xl" : "text-lg"}`}
          >
            {insight.title}
          </h3>
        </div>
      </div>

      {/* Key Metric */}
      <div className="mb-6">
        <p
          className={`font-bold gradient-text ${isFeatured ? "text-4xl" : "text-3xl"}`}
        >
          {insight.key_metric}
        </p>
        <p className="text-sm text-gray-500 mt-1">{insight.key_metric_label}</p>
      </div>

      {/* Summary */}
      <p
        className={`text-gray-400 leading-relaxed mb-6 ${isFeatured ? "text-base" : "text-sm"}`}
      >
        {insight.summary}
      </p>

      {/* Supporting Data */}
      {insight.supporting_data.length > 0 && (
        <div className="space-y-3 mb-6">
          {insight.supporting_data.map((point, i) => (
            <div
              key={i}
              className="flex items-center justify-between py-2 border-b border-navy-700/30 last:border-0"
            >
              <span className="text-sm text-gray-500">{point.label}</span>
              <span className="text-sm font-medium text-white">
                {point.value}
              </span>
            </div>
          ))}
        </div>
      )}

      {/* Chart */}
      {insight.chart_data.length > 0 && (
        <div className={`${isFeatured ? "h-48" : "h-36"}`}>
          <DataViz
            data={insight.chart_data}
            type={insight.chart_type || "bar"}
          />
        </div>
      )}
    </div>
  );
}
