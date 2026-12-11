"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

import { api, type Health } from "@/lib/api";

// Screens from the design. "ready: false" ones arrive in later build steps.
const NAV = [
  { href: "/jobs", label: "Find jobs", ready: false },
  { href: "/", label: "New application", ready: true },
  { href: "/review", label: "Review", ready: false },
  { href: "/profile", label: "Master profile", ready: false },
  { href: "/tracks", label: "Tracks and job types", ready: false },
  { href: "/coach", label: "Gap Coach", ready: false },
  { href: "/history", label: "History", ready: false },
  { href: "/rules", label: "Rule tester", ready: true },
];

export default function Header() {
  const pathname = usePathname();
  const [health, setHealth] = useState<Health | null>(null);
  const [offline, setOffline] = useState(false);

  useEffect(() => {
    api
      .health()
      .then(setHealth)
      .catch(() => setOffline(true));
  }, []);

  return (
    <header className="header">
      <div className="header-inner">
        <Link href="/" className="brand">
          <svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true">
            <rect x="3" y="2" width="16" height="22" rx="3" fill="none" stroke="#5EEAD4" strokeWidth="2" />
            <path d="M7 9h8M7 13h8M7 17h5" stroke="#5EEAD4" strokeWidth="2" strokeLinecap="round" />
            <circle cx="21" cy="20" r="5" fill="#F59E0B" />
          </svg>
          CV Tailor
        </Link>
        <nav aria-label="Main" className="nav">
          {NAV.map((item) =>
            item.ready ? (
              <Link
                key={item.href}
                href={item.href}
                className={pathname === item.href ? "nav-link active" : "nav-link"}
                aria-current={pathname === item.href ? "page" : undefined}
              >
                {item.label}
              </Link>
            ) : (
              <span key={item.href} className="nav-link soon" title="Coming in a later build step">
                {item.label}
              </span>
            ),
          )}
        </nav>
        <span className={offline ? "status bad" : health?.llm_configured ? "status good" : "status warn"}>
          {offline
            ? "Backend offline"
            : health === null
              ? "Checking…"
              : health.llm_configured
                ? "AI key set"
                : "AI key missing"}
        </span>
      </div>
    </header>
  );
}
