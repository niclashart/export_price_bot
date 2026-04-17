"use client";

import { useState } from "react";
import CalculateForm from "@/components/CalculateForm";
import ImportForm from "@/components/ImportForm";
import HistoryTable from "@/components/HistoryTable";

type Tab = "calculate" | "import" | "history";

export default function Home() {
  const [tab, setTab] = useState<Tab>("calculate");

  const tabs: { id: Tab; label: string }[] = [
    { id: "calculate", label: "Berechnen" },
    { id: "import", label: "Preise importieren" },
    { id: "history", label: "Historie" },
  ];

  return (
    <div className="flex-1 flex flex-col">
      <header className="border-b px-6 py-4">
        <h1 className="text-xl font-bold">Export Price Bot</h1>
      </header>
      <nav className="border-b px-6">
        <div className="flex gap-1">
          {tabs.map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`px-4 py-2 text-sm font-medium rounded-t -mb-px border-b-2 ${
                tab === t.id
                  ? "border-blue-500 text-blue-400"
                  : "border-transparent text-zinc-400 hover:text-zinc-200"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </nav>
      <main className="flex-1 p-6">
        {tab === "calculate" && <CalculateForm />}
        {tab === "import" && <ImportForm />}
        {tab === "history" && <HistoryTable />}
      </main>
    </div>
  );
}
