import JobAnalyzer from "@/components/JobAnalyzer";

export default function NewApplicationPage() {
  return (
    <>
      <p className="eyebrow">New application</p>
      <h1>Tailor your CV to a job</h1>
      <p className="muted">
        Step 1 of the build: paste a job ad and see what the employer wants. CV and cover letter
        generation arrive in the next steps.
      </p>
      <JobAnalyzer />
    </>
  );
}
