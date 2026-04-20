"use client";

import { useState } from "react";
import { api, type ShipmentQuoteResponse, type PackageDimensions } from "@/lib/api";

const COUNTRY_NAMES: Record<string, string> = {
  DE: "Deutschland", CV: "Cape Verde", UA: "Ukraine", PA: "Panama",
  CL: "Chile", US: "USA", GB: "Grossbritannien", FR: "Frankreich",
};

export default function QuoteForm() {
  const [country, setCountry] = useState("");
  const [originCountry, setOriginCountry] = useState("DE");
  const [description, setDescription] = useState("");
  const [lengthCm, setLengthCm] = useState("");
  const [widthCm, setWidthCm] = useState("");
  const [heightCm, setHeightCm] = useState("");
  const [weightKg, setWeightKg] = useState("");
  const [quantity, setQuantity] = useState("1");
  const [unNumber, setUnNumber] = useState("");
  const [hazardClass, setHazardClass] = useState("");
  const [stackable, setStackable] = useState(true);
  const [incoterm, setIncoterm] = useState("DAP");
  const [scope, setScope] = useState("Door to Door");
  const [result, setResult] = useState<ShipmentQuoteResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const loadCevaExample = () => {
    setOriginCountry("DE");
    setCountry("CL");
    setDescription("IT Equipment");
    setLengthCm("120");
    setWidthCm("80");
    setHeightCm("160");
    setWeightKg("205.6");
    setQuantity("9");
    setUnNumber("UN3481");
    setHazardClass("9");
    setStackable(true);
    setIncoterm("DAP");
    setScope("Door to Door");
    setResult(null);
    setError("");
  };

  const loadSmallPkgExample = () => {
    setOriginCountry("DE");
    setCountry("UA");
    setDescription("IT Equipment");
    setLengthCm("66");
    setWidthCm("41");
    setHeightCm("17");
    setWeightKg("6");
    setQuantity("1");
    setUnNumber("");
    setHazardClass("");
    setStackable(false);
    setIncoterm("DAP");
    setScope("Door to Door");
    setResult(null);
    setError("");
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setResult(null);
    setLoading(true);
    try {
      const res = await api.quote({
        packages: [{
          length_cm: parseFloat(lengthCm),
          width_cm: parseFloat(widthCm),
          height_cm: parseFloat(heightCm),
          actual_weight_kg: parseFloat(weightKg),
          quantity: parseInt(quantity, 10),
        }],
        destination_country: country,
        origin_country: originCountry,
        description: description || undefined,
        un_number: unNumber || undefined,
        hazard_class: hazardClass || undefined,
        stackable,
        incoterm,
        scope,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unbekannter Fehler");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      {/* Left: Form */}
      <div>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-semibold text-white">Versandquote anfordern</h2>
            <p className="text-sm text-muted mt-1">Paketdetails eingeben, Angebot erhalten.</p>
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={loadCevaExample}
              className="rounded-lg border border-border px-3 py-1.5 text-xs font-medium text-muted hover:text-white hover:border-primary/30 transition-colors"
            >
              CEVA-Beispiel laden
            </button>
            <button
              type="button"
              onClick={loadSmallPkgExample}
              className="rounded-lg border border-border px-3 py-1.5 text-xs font-medium text-muted hover:text-white hover:border-primary/30 transition-colors"
            >
              Kleinpaket-Beispiel
            </button>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Routing */}
          <Section title="Routing" icon="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7">
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Ursprung</label>
                <input type="text" value={originCountry} onChange={(e) => setOriginCountry(e.target.value.toUpperCase())}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  placeholder="DE" maxLength={2} />
              </div>
              <div className="flex items-end">
                <svg className="w-5 h-5 text-muted mb-2 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
                </svg>
              </div>
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Ziel</label>
                <input type="text" value={country} onChange={(e) => setCountry(e.target.value.toUpperCase())}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  placeholder="CV, UA, PA, CL..." maxLength={2} required />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3 mt-3">
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Warenbeschreibung</label>
                <input type="text" value={description} onChange={(e) => setDescription(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  placeholder="z.B. IT Equipment" />
              </div>
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Scope</label>
                <select value={scope} onChange={(e) => setScope(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none">
                  <option value="Door to Door">Door to Door</option>
                  <option value="Airport to Airport">Airport to Airport</option>
                  <option value="Door to Airport">Door to Airport</option>
                </select>
              </div>
            </div>
          </Section>

          {/* Frachtdaten */}
          <Section title="Frachtdaten" icon="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4">
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Laenge (cm)</label>
                <input type="number" value={lengthCm} onChange={(e) => setLengthCm(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  min="0.1" step="0.1" placeholder="120" required />
              </div>
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Breite (cm)</label>
                <input type="number" value={widthCm} onChange={(e) => setWidthCm(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  min="0.1" step="0.1" placeholder="80" required />
              </div>
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Hoehe (cm)</label>
                <input type="number" value={heightCm} onChange={(e) => setHeightCm(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  min="0.1" step="0.1" placeholder="160" required />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3 mt-3">
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Gewicht pro Paket (kg)</label>
                <input type="number" value={weightKg} onChange={(e) => setWeightKg(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  min="0.1" step="0.1" placeholder="205.6" required />
              </div>
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Anzahl</label>
                <input type="number" value={quantity} onChange={(e) => setQuantity(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  min="1" required />
              </div>
            </div>
          </Section>

          {/* Besonderheiten */}
          <Section title="Besonderheiten" icon="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">UN-Nummer</label>
                <input type="text" value={unNumber} onChange={(e) => setUnNumber(e.target.value.toUpperCase())}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  placeholder="UN3481" />
              </div>
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Gefahrgut-Klasse</label>
                <input type="text" value={hazardClass} onChange={(e) => setHazardClass(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none"
                  placeholder="9" />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3 mt-3">
              <div>
                <label className="block text-xs font-medium text-muted mb-1 uppercase tracking-wide">Incoterm</label>
                <select value={incoterm} onChange={(e) => setIncoterm(e.target.value)}
                  className="w-full rounded-lg border border-border bg-background px-3 py-2 text-white text-sm focus:border-primary outline-none">
                  <option value="DAP">DAP – Geliefert (Ort)</option>
                  <option value="DDP">DDP – Geliefert (verzollt)</option>
                  <option value="EXW">EXW – Ab Werk</option>
                  <option value="FCA">FCA – Frachtfrei</option>
                  <option value="CIP">CIP – Fracht+Versicherung</option>
                </select>
              </div>
              <div className="flex items-end pb-1">
                <label className="flex items-center gap-2 cursor-pointer">
                  <input type="checkbox" checked={stackable} onChange={(e) => setStackable(e.target.checked)}
                    className="w-4 h-4 rounded border-border" />
                  <span className="text-sm text-muted">Stapelbar</span>
                </label>
              </div>
            </div>
          </Section>

          <button type="submit" disabled={loading}
            className="w-full rounded-lg bg-primary px-6 py-3 text-white font-medium hover:bg-primary-hover transition-colors disabled:opacity-50 flex items-center justify-center gap-2">
            {loading ? (
              <><Spinner /> Berechne...</>
            ) : "Quote anfordern"}
          </button>
        </form>

        {error && (
          <div className="mt-4 rounded-lg border border-danger/30 bg-danger/5 p-4 text-danger text-sm">{error}</div>
        )}
      </div>

      {/* Right: CEVA-style Quote Result */}
      <div>
        {!result && !error && <EmptyState />}

        {result && <QuoteDocument result={result} />}
      </div>
    </div>
  );
}

/* ─── CEVA-style Quote Document ─────────────────────────────── */

function QuoteDocument({ result }: { result: ShipmentQuoteResponse }) {
  const pkg = result.packages[0];
  const volPerPkg = pkg ? (pkg.length_cm * pkg.width_cm * pkg.height_cm / 1_000_000).toFixed(2) : "–";
  const originName = COUNTRY_NAMES[result.origin_country] || result.origin_country;
  const destName = COUNTRY_NAMES[result.destination_country] || result.destination_country;
  const today = new Date().toLocaleDateString("de-DE");
  const validUntil = new Date(Date.now() + 15 * 86400000).toLocaleDateString("de-DE");

  return (
    <div className="rounded-xl border border-border bg-card/80 overflow-hidden">
      {/* Header bar */}
      <div className="bg-primary/10 border-b border-primary/20 px-6 py-3 flex items-center justify-between">
        <div>
          <p className="text-xs text-muted uppercase tracking-wide">Angebot</p>
          <p className="text-sm font-semibold text-white">{result.scope} — Incoterm: {result.incoterm}</p>
        </div>
        <div className="text-right text-xs text-muted">
          <p>Datum: {today}</p>
          <p>Gueltig bis: {validUntil}</p>
        </div>
      </div>

      <div className="p-6 space-y-5">
        {/* Routing */}
        <div>
          <h4 className="text-xs font-semibold text-muted uppercase tracking-wide mb-2">Routing</h4>
          <div className="flex items-center gap-3 text-sm">
            <span className="px-3 py-1 rounded bg-accent/10 text-accent font-medium">{result.origin_country} — {originName}</span>
            <svg className="w-4 h-4 text-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
            </svg>
            <span className="px-3 py-1 rounded bg-primary/10 text-primary font-medium">{result.destination_country} — {destName}</span>
          </div>
        </div>

        {/* Frachtinformationen */}
        <div>
          <h4 className="text-xs font-semibold text-muted uppercase tracking-wide mb-2">Ihre Frachtinformationen</h4>
          <div className="rounded-lg border border-border overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-background/50 border-b border-border text-xs text-muted uppercase tracking-wide">
                  <th className="px-4 py-2 text-left">Menge</th>
                  <th className="px-4 py-2 text-left">Beschreibung</th>
                  <th className="px-4 py-2 text-left">Abmessungen</th>
                  <th className="px-4 py-2 text-right">Vol./Einheit</th>
                  <th className="px-4 py-2 text-right">Gew./Einheit</th>
                  <th className="px-4 py-2 text-left">Besonderheiten</th>
                </tr>
              </thead>
              <tbody>
                <tr className="border-b border-border/50">
                  <td className="px-4 py-2.5">{result.package_count}</td>
                  <td className="px-4 py-2.5">{result.description || "–"}</td>
                  <td className="px-4 py-2.5 font-mono text-xs">
                    {pkg ? `${pkg.length_cm}x${pkg.width_cm}x${pkg.height_cm} cm` : "–"}
                  </td>
                  <td className="px-4 py-2.5 text-right">{volPerPkg} m³</td>
                  <td className="px-4 py-2.5 text-right">{pkg?.actual_weight_kg ?? "–"} kg</td>
                  <td className="px-4 py-2.5 text-xs text-muted">
                    {result.un_number && <span>Gefahrgut-Klasse: {result.hazard_class} | UN: {result.un_number}</span>}
                    {result.stackable && (result.un_number ? " | " : "") + "Stapelbar: Ja"}
                  </td>
                </tr>
              </tbody>
              <tfoot>
                <tr className="bg-background/30 text-xs font-medium">
                  <td className="px-4 py-2" colSpan={3}>Gesamt: {result.package_count} Pakete | {result.total_volume_m3} m³</td>
                  <td className="px-4 py-2 text-right" colSpan={3}>Gesamtgewicht: {result.total_actual_weight_kg.toLocaleString("de-DE")} kg</td>
                </tr>
              </tfoot>
            </table>
          </div>
        </div>

        {/* Anrechenbares Gewicht */}
        <div className="grid grid-cols-3 gap-3">
          <div className="rounded-lg border border-border p-3 text-center">
            <p className="text-xs text-muted">Tatsaechl. Gewicht</p>
            <p className="text-lg font-bold text-white">{result.total_actual_weight_kg.toLocaleString("de-DE")} kg</p>
          </div>
          <div className="rounded-lg border border-border p-3 text-center">
            <p className="text-xs text-muted">Volumengewicht (1:6)</p>
            <p className="text-lg font-bold text-accent">{result.volumetric_weight_kg.toLocaleString("de-DE")} kg</p>
          </div>
          <div className="rounded-lg border-2 border-primary/40 bg-primary/5 p-3 text-center">
            <p className="text-xs text-primary font-medium">Anrechenbares Gewicht</p>
            <p className="text-lg font-bold text-primary">{result.chargeable_weight_kg.toLocaleString("de-DE")} kg</p>
          </div>
        </div>

        {/* Angebote */}
        <div>
          <h4 className="text-xs font-semibold text-muted uppercase tracking-wide mb-3">Angebote</h4>
          {result.shipping_options.length === 0 ? (
            <p className="text-muted text-sm py-4 text-center">Keine Preise fuer dieses Ziel gefunden.</p>
          ) : (
            <div className="space-y-3">
              {result.shipping_options.map((opt, i) => (
                <div key={i}
                  className={`rounded-lg border p-4 transition-colors ${
                    i === 0 ? "border-success/40 bg-success/5" : "border-border hover:border-primary/20"
                  }`}>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className={`w-9 h-9 rounded-lg flex items-center justify-center text-xs font-bold ${
                        i === 0 ? "bg-success/20 text-success" : "bg-muted/10 text-muted"
                      }`}>
                        {i === 0 ? "✓" : i + 1}
                      </div>
                      <div>
                        <p className="font-semibold text-white">{opt.carrier}</p>
                        <div className="flex gap-2 text-xs text-muted mt-0.5">
                          {opt.transit_days && <span>{opt.transit_days} Tage Transit</span>}
                          {opt.service_level && <span className="px-1.5 py-0.5 rounded bg-primary/10 text-primary">{opt.service_level.toUpperCase()}</span>}
                          <span>{opt.incoterm}</span>
                        </div>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className={`text-xl font-bold ${i === 0 ? "text-success" : "text-white"}`}>
                        {opt.price.toLocaleString("de-DE", { minimumFractionDigits: 2 })} {opt.currency}
                      </p>
                      {i === 0 && <span className="text-xs text-success/80">Bestpreis</span>}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

/* ─── Helpers ────────────────────────────────────────────────── */

function Section({ title, icon, children }: { title: string; icon: string; children: React.ReactNode }) {
  return (
    <div className="rounded-xl border border-border bg-card/30 p-4 space-y-3">
      <div className="flex items-center gap-2">
        <svg className="w-4 h-4 text-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={icon} />
        </svg>
        <h3 className="text-xs font-semibold text-muted uppercase tracking-wide">{title}</h3>
      </div>
      {children}
    </div>
  );
}

function EmptyState() {
  return (
    <div className="rounded-xl border border-border bg-card/50 p-12 text-center">
      <div className="w-16 h-16 rounded-full bg-primary/10 flex items-center justify-center mx-auto mb-4">
        <svg className="w-8 h-8 text-primary/50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
        </svg>
      </div>
      <h3 className="text-white font-medium mb-1">Keine Ergebnisse</h3>
      <p className="text-sm text-muted">Formular ausfuellen und „Quote anfordern" klicken.</p>
      <p className="text-xs text-muted mt-3">Tipp: Nutze „CEVA-Beispiel laden" fuer eine Demo.</p>
    </div>
  );
}

function Spinner() {
  return (
    <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
    </svg>
  );
}
