"use client";

import { useState } from "react";
import QuoteForm from "@/components/QuoteForm";
import ImportForm from "@/components/ImportForm";
import HistoryTable from "@/components/HistoryTable";

type Tab = "quote" | "import" | "history";

export default function Home() {
  const [tab, setTab] = useState<Tab>("quote");

  const tabs: { id: Tab; label: string; icon: string }[] = [
    { id: "quote", label: "Versandquote", icon: "M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" },
    { id: "import", label: "Preise importieren", icon: "M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" },
    { id: "history", label: "Verlauf", icon: "M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" },
  ];

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-border bg-card/50 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
            </svg>
          </div>
          <div>
            <h1 className="text-lg font-semibold text-white">Export Price Bot</h1>
            <p className="text-xs text-muted">Versandkosten schnell berechnen</p>
          </div>
        </div>
      </header>

      <nav className="border-b border-border bg-card/30">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex gap-0">
            {tabs.map((t) => (
              <button
                key={t.id}
                onClick={() => setTab(t.id)}
                className={`flex items-center gap-2 px-5 py-3 text-sm font-medium border-b-2 transition-colors ${
                  tab === t.id
                    ? "border-primary text-primary"
                    : "border-transparent text-muted hover:text-foreground hover:border-border"
                }`}
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={t.icon} />
                </svg>
                {t.label}
              </button>
            ))}
          </div>
        </div>
      </nav>

      <main className="flex-1">
        <div className="max-w-7xl mx-auto px-6 py-8">
          {tab === "quote" && <QuoteForm />}
          {tab === "import" && <ImportForm />}
          {tab === "history" && <HistoryTable />}
        </div>
      </main>
    </div>
  );
}
