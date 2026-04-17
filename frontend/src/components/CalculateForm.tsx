"use client";

import { useState } from "react";
import { api, type CalculateResponse } from "@/lib/api";

export default function CalculateForm() {
  const [sku, setSku] = useState("");
  const [quantity, setQuantity] = useState("");
  const [country, setCountry] = useState("");
  const [packaging, setPackaging] = useState("auto");
  const [result, setResult] = useState<CalculateResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setResult(null);
    setLoading(true);
    try {
      const res = await api.calculate({
        product_id: sku,
        quantity: parseInt(quantity, 10),
        destination_country: country,
        packaging_preference: packaging,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unbekannter Fehler");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="space-y-4 max-w-lg">
        <div>
          <label className="block text-sm font-medium mb-1">Produkt-SKU</label>
          <input
            type="text"
            value={sku}
            onChange={(e) => setSku(e.target.value)}
            className="w-full rounded border px-3 py-2 text-black"
            placeholder="z.B. SKU-12345"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Anzahl</label>
          <input
            type="number"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
            className="w-full rounded border px-3 py-2 text-black"
            min="1"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Zielland (ISO-Code)</label>
          <input
            type="text"
            value={country}
            onChange={(e) => setCountry(e.target.value.toUpperCase())}
            className="w-full rounded border px-3 py-2 text-black"
            placeholder="z.B. US, DE, CN"
            maxLength={2}
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Verpackung</label>
          <select
            value={packaging}
            onChange={(e) => setPackaging(e.target.value)}
            className="w-full rounded border px-3 py-2 text-black"
          >
            <option value="auto">Automatisch</option>
            <option value="pallet">Nur Paletten</option>
            <option value="carton">Kartons auf Paletten</option>
          </select>
        </div>
        <button
          type="submit"
          disabled={loading}
          className="rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? "Berechne..." : "Preis berechnen"}
        </button>
      </form>

      {error && (
        <div className="rounded border border-red-400 bg-red-50 p-3 text-red-700">{error}</div>
      )}

      {result && (
        <div className="space-y-4">
          <div className="rounded border p-4">
            <h3 className="font-semibold mb-2">Produkt: {result.product.name}</h3>
            <p className="text-sm text-zinc-400">
              Maße: {result.product.length_cm}x{result.product.width_cm}x{result.product.height_cm} cm |{" "}
              Gewicht: {result.product.weight_kg} kg
            </p>
          </div>

          <div className="rounded border p-4">
            <h3 className="font-semibold mb-2">Verpackung</h3>
            <p>
              {result.packaging.pallets} {result.packaging.pallet_type}n
              {result.packaging.cartons > 0 && ` | ${result.packaging.cartons} Kartons`}
            </p>
            <p className="text-sm text-zinc-400">
              Gesamtgewicht: {result.packaging.total_weight_kg} kg | Volumen:{" "}
              {result.packaging.total_volume_m3} m³
            </p>
          </div>

          <div className="rounded border p-4">
            <h3 className="font-semibold mb-2">Versandoptionen</h3>
            {result.shipping_options.length === 0 ? (
              <p className="text-zinc-400">Keine Preise gefunden.</p>
            ) : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left">
                    <th className="pb-2">Versandhaus</th>
                    <th className="pb-2">Preis</th>
                    <th className="pb-2">Laufzeit</th>
                  </tr>
                </thead>
                <tbody>
                  {result.shipping_options.map((opt, i) => (
                    <tr key={i} className="border-b last:border-0">
                      <td className="py-2">{opt.carrier}</td>
                      <td className="py-2">
                        {opt.price.toFixed(2)} {opt.currency}
                      </td>
                      <td className="py-2">
                        {opt.transit_days ? `${opt.transit_days} Tage` : "–"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
