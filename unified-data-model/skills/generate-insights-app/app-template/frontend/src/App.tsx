import { useEffect, useState } from "react";
import NavBar from "./components/NavBar";
import HeroSection from "./components/HeroSection";
import InsightCard from "./components/InsightCard";
import { InsightsData, placeholderData } from "./data/insights";

export default function App() {
  const [data, setData] = useState<InsightsData>(placeholderData);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/insights")
      .then((r) => r.json())
      .then((d) => {
        if (d.insights && d.insights.length > 0) {
          setData(d);
        }
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const costInsight = data.insights.find((i) => i.id === "cost_reduction");
  const profitInsight = data.insights.find((i) => i.id === "profit_growth");
  const otherInsights = data.insights.filter(
    (i) => i.id !== "cost_reduction" && i.id !== "profit_growth"
  );

  return (
    <div className="min-h-screen bg-navy-950">
      <NavBar />

      {/* Hero */}
      <section id="overview" className="pt-32 pb-22">
        <div className="max-w-7xl mx-auto px-6">
          <div className="fade-in mb-6">
            <p className="text-sm font-medium tracking-[0.2em] uppercase text-accent-blue mb-4">
              Unified Data Model
            </p>
            <h1 className="text-hero max-w-4xl leading-tight mb-6">
              <span className="text-white">Key Insights</span>
              <br />
              <span className="gradient-text">Across All Sources</span>
            </h1>
            <p className="text-lg text-gray-400 max-w-2xl">
              Deep research across your unified data model, powered by
              Databricks Genie. 10 key insights including cost reduction and
              profit growth opportunities.
            </p>
          </div>
        </div>
      </section>

      {/* Hero Metrics */}
      <HeroSection metrics={data.hero_metrics} />

      <div className="section-divider my-18" />

      {/* Priority Insights: Cost & Profit */}
      {(costInsight || profitInsight) && (
        <section id="priorities" className="py-22">
          <div className="max-w-7xl mx-auto px-6">
            <p className="text-sm font-medium tracking-[0.2em] uppercase text-accent-purple mb-4">
              Priority Actions
            </p>
            <h2 className="text-3xl font-bold text-white mb-12">
              Cost & Revenue Optimization
            </h2>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {costInsight && (
                <InsightCard insight={costInsight} variant="featured" />
              )}
              {profitInsight && (
                <InsightCard insight={profitInsight} variant="featured" />
              )}
            </div>
          </div>
        </section>
      )}

      <div className="section-divider my-18" />

      {/* All Other Insights */}
      <section id="insights" className="py-22">
        <div className="max-w-7xl mx-auto px-6">
          <p className="text-sm font-medium tracking-[0.2em] uppercase text-accent-blue mb-4">
            Deep Research
          </p>
          <h2 className="text-3xl font-bold text-white mb-12">
            Detailed Analysis
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {otherInsights.map((insight, i) => (
              <div
                key={insight.id}
                className="insight-card slide-up"
                style={{ animationDelay: `${(i % 5) * 0.1 + 0.1}s` }}
              >
                <InsightCard insight={insight} />
              </div>
            ))}
          </div>
        </div>
      </section>

      <div className="section-divider my-18" />

      {/* Footer */}
      <footer className="py-18">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <p className="text-sm text-gray-500">
            Generated {new Date(data.generated_at).toLocaleDateString()} via
            Databricks Genie Deep Research
          </p>
          <p className="text-xs text-gray-600 mt-2">
            Unified Data Model &middot; Powered by Databricks
          </p>
        </div>
      </footer>

      {loading && (
        <div className="fixed inset-0 bg-navy-950/80 flex items-center justify-center z-50">
          <div className="text-center">
            <div className="w-12 h-12 border-2 border-accent-blue border-t-transparent rounded-full animate-spin mx-auto mb-4" />
            <p className="text-gray-400">Loading insights...</p>
          </div>
        </div>
      )}
    </div>
  );
}
