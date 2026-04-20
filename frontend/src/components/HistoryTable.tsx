"use client";

import { useEffect, useState } from "react";
import { api, type CalculationHistory } from "@/lib/api";

export default function HistoryTable() {
  const [history, setHistory] = useState<CalculationHistory[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getHistory()
      .then(setHistory)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <svg className="animate-spin h-6 w-6 text-primary" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
      </div>
    );
  }

  if (history.length === 0) {
    return (
      <div className="rounded-xl border border-border bg-card/50 p-12 text-center">
        <h3 className="text-white font-medium mb-1">Keine Eintraege</h3>
        <p className="text-sm text-muted">Bisherige Berechnungen erscheinen hier.</p>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-white">Berechnungsverlauf</h2>
        <p className="text-sm text-muted mt-1">{history.length} Eintraege</p>
      </div>

      <div className="rounded-xl border border-border overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-card/50 border-b border-border">
              <th className="text-left px-5 py-3 text-xs font-semibold text-muted uppercase tracking-wide">SKU</th>
              <th className="text-left px-5 py-3 text-xs font-semibold text-muted uppercase tracking-wide">Anzahl</th>
              <th className="text-left px-5 py-3 text-xs font-semibold text-muted uppercase tracking-wide">Land</th>
              <th className="text-left px-5 py-3 text-xs font-semibold text-muted uppercase tracking-wide">Paletten</th>
              <th className="text-left px-5 py-3 text-xs font-semibold text-muted uppercase tracking-wide">Gewicht</th>
              <th className="text-left px-5 py-3 text-xs font-semibold text-muted uppercase tracking-wide">Spediteur</th>
              <th className="text-right px-5 py-3 text-xs font-semibold text-muted uppercase tracking-wide">Preis</th>
              <th className="text-left px-5 py-3 text-xs font-semibold text-muted uppercase tracking-wide">Datum</th>
            </tr>
          </thead>
          <tbody>
            {history.map((h) => (
              <tr key={h.id} className="border-b border-border last:border-0 hover:bg-card-hover transition-colors">
                <td className="px-5 py-3 font-mono text-xs">{h.product_sku}</td>
                <td className="px-5 py-3">{h.quantity}</td>
                <td className="px-5 py-3">
                  <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-primary/10 text-primary">
                    {h.destination_country}
                  </span>
                </td>
                <td className="px-5 py-3">{h.total_pallets}</td>
                <td className="px-5 py-3">{h.total_weight_kg} kg</td>
                <td className="px-5 py-3 text-muted">{h.best_carrier || "–"}</td>
                <td className="px-5 py-3 text-right font-medium">
                  {h.best_price != null ? `${h.best_price.toLocaleString("de-DE", { minimumFractionDigits: 2 })} EUR` : "–"}
                </td>
                <td className="px-5 py-3 text-muted text-xs">
                  {new Date(h.created_at).toLocaleDateString("de-DE")}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
