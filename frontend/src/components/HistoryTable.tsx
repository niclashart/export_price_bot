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

  if (loading) return <p>Lade Historie...</p>;
  if (history.length === 0) return <p className="text-zinc-400">Noch keine Berechnungen.</p>;

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b text-left">
            <th className="pb-2">SKU</th>
            <th className="pb-2">Anzahl</th>
            <th className="pb-2">Land</th>
            <th className="pb-2">Paletten</th>
            <th className="pb-2">Gewicht</th>
            <th className="pb-2">Bester Versand</th>
            <th className="pb-2">Preis</th>
            <th className="pb-2">Datum</th>
          </tr>
        </thead>
        <tbody>
          {history.map((h) => (
            <tr key={h.id} className="border-b last:border-0">
              <td className="py-2">{h.product_sku}</td>
              <td className="py-2">{h.quantity}</td>
              <td className="py-2">{h.destination_country}</td>
              <td className="py-2">{h.total_pallets}</td>
              <td className="py-2">{h.total_weight_kg} kg</td>
              <td className="py-2">{h.best_carrier || "–"}</td>
              <td className="py-2">{h.best_price != null ? `${h.best_price.toFixed(2)} EUR` : "–"}</td>
              <td className="py-2">{new Date(h.created_at).toLocaleDateString("de-DE")}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
