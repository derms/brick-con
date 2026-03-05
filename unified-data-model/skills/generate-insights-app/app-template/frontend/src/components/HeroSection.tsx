import { TrendingUp, TrendingDown, Minus } from "lucide-react";
import { HeroMetric } from "../data/insights";

interface Props {
  metrics: HeroMetric[];
}

export default function HeroSection({ metrics }: Props) {
  if (metrics.length === 0) return null;

  const trendIcon = (trend?: "up" | "down" | "neutral") => {
    if (trend === "up")
      return <TrendingUp className="w-4 h-4 text-emerald-400" />;
    if (trend === "down")
      return <TrendingDown className="w-4 h-4 text-red-400" />;
    return <Minus className="w-4 h-4 text-gray-500" />;
  };

  const trendColor = (trend?: "up" | "down" | "neutral") => {
    if (trend === "up") return "text-emerald-400";
    if (trend === "down") return "text-red-400";
    return "text-gray-500";
  };

  return (
    <section className="py-12">
      <div className="max-w-7xl mx-auto px-6">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
          {metrics.map((metric, i) => (
            <div
              key={i}
              className="fade-in bg-navy-800/50 rounded-2xl p-8 border border-navy-700/50"
              style={{ animationDelay: `${i * 0.1 + 0.2}s` }}
            >
              <p className="text-xs font-medium tracking-[0.15em] uppercase text-gray-500 mb-3">
                {metric.label}
              </p>
              <p className="text-hero-sm font-bold text-white mb-2">
                {metric.value}
              </p>
              {metric.change && (
                <div className="flex items-center gap-1.5">
                  {trendIcon(metric.trend)}
                  <span
                    className={`text-sm font-medium ${trendColor(metric.trend)}`}
                  >
                    {metric.change}
                  </span>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
