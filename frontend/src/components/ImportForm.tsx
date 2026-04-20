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
    <div className="max-w-xl">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-white">Versandpreise importieren</h2>
        <p className="text-sm text-muted mt-1">
          CSV- oder Excel-Datei mit Preisstaffeln hochladen.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="rounded-xl border border-border bg-card/30 p-6 space-y-5">
        <div>
          <label className="block text-xs font-medium text-muted mb-1.5 uppercase tracking-wide">Preisliste (CSV / Excel)</label>
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="w-full rounded-lg border border-border bg-background px-4 py-2.5 text-white file:mr-4 file:py-1 file:px-3 file:rounded-md file:border-0 file:text-sm file:font-medium file:bg-primary/10 file:text-primary hover:file:bg-primary/20"
            required
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-muted mb-1.5 uppercase tracking-wide">Spediteur (optional)</label>
          <input
            type="text"
            value={carrierName}
            onChange={(e) => setCarrierName(e.target.value)}
            className="w-full rounded-lg border border-border bg-background px-4 py-2.5 text-white placeholder-muted/50 focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-colors"
            placeholder="Wird aus Datei gelesen falls leer"
          />
        </div>
        <button
          type="submit"
          disabled={loading || !file}
          className="rounded-lg bg-primary px-6 py-2.5 text-white font-medium hover:bg-primary-hover transition-colors disabled:opacity-50"
        >
          {loading ? "Importiere..." : "Importieren"}
        </button>
      </form>

      {error && (
        <div className="mt-4 rounded-lg border border-danger/30 bg-danger/5 p-4 text-danger text-sm">
          {error}
        </div>
      )}

      {result && (
        <div className="mt-4 rounded-lg border border-success/30 bg-success/5 p-4">
          <p className="text-success font-medium">
            {result.rows_imported} Zeilen importiert fuer <strong>{result.carrier_name}</strong>
          </p>
          {result.errors.length > 0 && (
            <div className="mt-2 text-sm text-danger">
              <ul className="list-disc pl-5">
                {result.errors.map((err, i) => <li key={i}>{err}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
