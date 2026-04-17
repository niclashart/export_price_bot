import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Export Price Bot",
  description: "Versandkosten für Warenexport berechnen",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="de" className="h-full antialiased">
      <body className="min-h-full flex flex-col bg-zinc-950 text-zinc-100">{children}</body>
    </html>
  );
}
