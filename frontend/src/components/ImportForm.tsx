"use client";

import { useState } from "react";
import { api, type ImportResult } from "@/lib/api";

export default function ImportForm() {
  const [file, setFile] = useState<File | null>(null);
  const [carrierName, setCarrierName] = useState("");
  const [result, setResult] = useState<ImportResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setError("");
    setResult(null);
    setLoading(true);
    try {
      const res = await api.importPrices(file, carrierName || undefined);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unbekannter Fehler");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-lg space-y-4">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-1">Preisliste (CSV/Excel)</label>
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="w-full rounded border px-3 py-2 text-black"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Versandhaus-Name (optional)</label>
          <input
            type="text"
            value={carrierName}
            onChange={(e) => setCarrierName(e.target.value)}
            className="w-full rounded border px-3 py-2 text-black"
            placeholder="Wird aus Datei gelesen falls leer"
          />
        </div>
        <button
          type="submit"
          disabled={loading || !file}
          className="rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? "Importiere..." : "Importieren"}
        </button>
      </form>

      {error && (
        <div className="rounded border border-red-400 bg-red-50 p-3 text-red-700">{error}</div>
      )}

      {result && (
        <div className="rounded border p-4">
          <p>
            <strong>{result.rows_imported}</strong> Zeilen importiert für{" "}
            <strong>{result.carrier_name}</strong>
          </p>
          {result.errors.length > 0 && (
            <div className="mt-2 text-sm text-red-600">
              <p className="font-medium">Fehler:</p>
              <ul className="list-disc pl-5">
                {result.errors.map((err, i) => (
                  <li key={i}>{err}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
