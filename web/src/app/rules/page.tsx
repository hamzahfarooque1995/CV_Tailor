import RuleTester from "@/components/RuleTester";

export default function RulesPage() {
  return (
    <>
      <p className="eyebrow">Rule book</p>
      <h1>Test a sentence against your rules</h1>
      <p className="muted">
        Pattern and word rules are checked by code. Style and content rules will be checked by the AI
        in a later step.
      </p>
      <RuleTester />
    </>
  );
}
