// Talks to the backend (the "api" folder). The address comes from web/.env.local.
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Requirement = { id: string; text: string; kind: "must" | "nice" };
export type LanguageRequirement = { language: string; level: "required" | "plus" };

export type JobAnalysis = {
  title: string;
  company: string | null;
  location: string | null;
  seniority: string;
  job_type: "industry" | "academic" | "startup" | "public_sector" | "unknown";
  requirements: Requirement[];
  keywords: string[];
  languages: LanguageRequirement[];
  deadline: string | null;
};

export type AnalyzeJobResponse = {
  analysis: JobAnalysis;
  language_check: { needs_attention: boolean; message: string } | null;
};

export type Rule = {
  id: string;
  type: "pattern" | "word" | "style" | "content";
  value: string;
  description: string | null;
  applies_to: "cv" | "cover_letter" | "both";
  enabled: boolean;
  locked: boolean;
};

export type Violation = {
  rule_id: string;
  rule_type: Rule["type"];
  match: string;
  start: number;
  end: number;
  message: string;
};

export type CheckRulesResponse = { violations: Violation[]; needs_ai_check: string[] };

export type Health = { status: string; version: string; llm_configured: boolean };

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new Error(
      `Cannot reach the backend at ${API_URL}. Is it running? (see docs/DEVELOPMENT.md)`,
    );
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = typeof body?.detail === "string" ? body.detail : `Error ${response.status}`;
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: () => request<Health>("/health"),
  analyzeJob: (text: string, languageCheck: boolean) =>
    request<AnalyzeJobResponse>("/api/v1/jobs/analyze", {
      method: "POST",
      body: JSON.stringify({ text, language_check: languageCheck }),
    }),
  defaultRules: () => request<Rule[]>("/api/v1/rules/defaults"),
  checkRules: (text: string, rules?: Rule[]) =>
    request<CheckRulesResponse>("/api/v1/rules/check", {
      method: "POST",
      body: JSON.stringify({ text, rules }),
    }),
};
