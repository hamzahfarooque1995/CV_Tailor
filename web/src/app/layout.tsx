import type { Metadata } from "next";
import type { ReactNode } from "react";

import Header from "@/components/Header";

import "./globals.css";

export const metadata: Metadata = {
  title: "CV Tailor",
  description: "Tailor your CV and cover letter to each job, honestly.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Header />
        <main className="page">{children}</main>
      </body>
    </html>
  );
}
