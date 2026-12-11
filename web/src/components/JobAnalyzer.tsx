"use client";

import { useState } from "react";

import { api, type AnalyzeJobResponse } from "@/lib/api";

const JOB_TYPE_LABEL: Record<string, string> = {
  industry: "Industry",
  academic: "Academic",
  startup: "Startup",
  public_sector: "Public sector",
  unknown: "Unknown",
};

export default function JobAnalyzer() {
  const [text, setText] = useState("");
  const [languageCheck, setLanguageCheck] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeJobResponse | null>(null);

  async function onAnalyze() {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      setResult(await api.analyzeJob(text, languageCheck));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  const tooShort = text.trim().length < 50;

  return (
    <div className="two-col">
      <section className="card">
        <h2>1. Job description</h2>
        <label htmlFor="jd" className="label">
          Paste the full job ad
        </label>
        <textarea
          id="jd"
          rows={12}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste the job ad here (at least 50 characters)"
        />
        <label className="check-row">
          <span>
            <strong>Language check</strong>
            <span className="muted small">Warn me if the job needs a language other than English</span>
          </span>
          <input
            type="checkbox"
            checked={languageCheck}
            onChange={(e) => setLanguageCheck(e.target.checked)}
          />
        </label>
        <button className="btn primary" onClick={onAnalyze} disabled={loading || tooShort}>
          {loading ? "Reading the job ad…" : "Analyse job"}
        </button>
        {error && (
          <p className="alert bad" role="alert">
            {error}
          </p>
        )}
      </section>

      <section className="card">
        <h2>Job analysis</h2>
        {!result && !loading && <p className="muted">The result appears here.</p>}
        {loading && <p className="muted">Asking the AI to read the ad…</p>}
        {result && (
          <>
            <p className="job-title">{result.analysis.title}</p>
            <p className="muted">
              {[result.analysis.company, result.analysis.location].filter(Boolean).join(" · ") ||
                "Company and location not stated"}
            </p>
            <div className="chips">
              <span className="chip dark">{JOB_TYPE_LABEL[result.analysis.job_type]}</span>
              <span className="chip">Seniority: {result.analysis.seniority}</span>
              {result.analysis.deadline && (
                <span className="chip warn">Deadline: {result.analysis.deadline}</span>
              )}
            </div>

            {result.language_check && (
              <p className={result.language_check.needs_attention ? "alert warn" : "alert info"}>
                <strong>Language check:</strong> {result.language_check.message}
              </p>
            )}

            <h3>Requirements</h3>
            <ul className="req-list">
              {result.analysis.requirements.map((r) => (
                <li key={r.id}>
                  <span className={r.kind === "must" ? "chip dark" : "chip"}>
                    {r.kind === "must" ? "Must" : "Nice"}
                  </span>
                  {r.text}
                </li>
              ))}
            </ul>

            {result.analysis.keywords.length > 0 && (
              <>
                <h3>Keywords</h3>
                <div className="chips">
                  {result.analysis.keywords.map((k) => (
                    <span key={k} className="chip">
                      {k}
                    </span>
                  ))}
                </div>
              </>
            )}
          </>
        )}
      </section>
    </div>
  );
}
