import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { QueryProvider } from "../providers/QueryProvider";
import { RouteProtection } from "../components/RouteProtection";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Výberko - Systém pre správu výberových konaní",
  description:
    "Výberko je moderný systém pre správu výberových konaní s podporou všetkých typov testov a hodnotení.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="sk">
      <body className={inter.className}>
        <QueryProvider>
          <RouteProtection>{children}</RouteProtection>
        </QueryProvider>
      </body>
    </html>
  );
}
