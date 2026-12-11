"use client";

import { Fragment, useEffect, useState } from "react";

import { api, type CheckRulesResponse, type Rule } from "@/lib/api";

// Splits the text into normal and highlighted pieces so broken rules show in red.
function highlight(text: string, result: CheckRulesResponse) {
  const pieces: { text: string; bad: boolean }[] = [];
  let pos = 0;
  for (const v of result.violations) {
    if (v.start < pos) continue;
    if (v.start > pos) pieces.push({ text: text.slice(pos, v.start), bad: false });
    pieces.push({ text: text.slice(v.start, v.end), bad: true });
    pos = v.end;
  }
  if (pos < text.length) pieces.push({ text: text.slice(pos), bad: false });
  return pieces;
}

export default function RuleTester() {
  const [rules, setRules] = useState<Rule[]>([]);
  const [text, setText] = useState("I am a passionate engineer — ready to build firmware.");
  const [result, setResult] = useState<CheckRulesResponse | null>(null);
  const [checkedText, setCheckedText] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .defaultRules()
      .then(setRules)
      .catch((err: Error) => setError(err.message));
  }, []);

  function toggle(id: string) {
    setRules((prev) => prev.map((r) => (r.id === id ? { ...r, enabled: !r.enabled } : r)));
  }

  async function onCheck() {
    setError(null);
    try {
      setResult(await api.checkRules(text, rules));
      setCheckedText(text);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    }
  }

  return (
    <div className="two-col">
      <section className="card">
        <h2>Rules for this test</h2>
        <p className="muted small">Untick a rule to skip it, just like &ldquo;rules for this run&rdquo;.</p>
        <ul className="rule-list">
          {rules.map((r) => (
            <li key={r.id}>
              <label>
                <input type="checkbox" checked={r.enabled} onChange={() => toggle(r.id)} />
                <span className={`chip type-${r.type}`}>{r.type}</span>
                {r.description ?? r.value}
              </label>
            </li>
          ))}
        </ul>
      </section>

      <section className="card">
        <h2>Test a sentence</h2>
        <label htmlFor="sentence" className="label">
          Your text
        </label>
        <textarea id="sentence" rows={4} value={text} onChange={(e) => setText(e.target.value)} />
        <button className="btn primary" onClick={onCheck} disabled={!text.trim()}>
          Check
        </button>
        {error && (
          <p className="alert bad" role="alert">
            {error}
          </p>
        )}
        {result && (
          <>
            <p className="tested">
              {highlight(checkedText, result).map((p, i) => (
                <Fragment key={i}>{p.bad ? <mark>{p.text}</mark> : p.text}</Fragment>
              ))}
            </p>
            <p className={result.violations.length ? "alert bad" : "alert good"}>
              {result.violations.length
                ? `${result.violations.length} rule${result.violations.length > 1 ? "s" : ""} broken: ${result.violations
                    .map((v) => v.message.replace("Breaks rule: ", ""))
                    .join("; ")}`
                : "No code-checked rules broken."}
            </p>
            {result.needs_ai_check.length > 0 && (
              <p className="muted small">
                Not checked yet (needs the AI): {result.needs_ai_check.join(", ")}
              </p>
            )}
          </>
        )}
      </section>
    </div>
  );
}
