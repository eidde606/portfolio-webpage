import { education } from "../content/education";
import { PageMeta } from "../../../shared/components/PageMeta";

export function EducationPage() {
  return (
    <>
      <PageMeta
        title="Education"
        description="Software engineering and AI engineering education."
        path="/education"
      />
      <main className="page-wrap page-content">
        <header className="page-heading">
          <p className="eyebrow">Education</p>
          <h1>A foundation in software engineering.</h1>
          <p className="page-intro">
            Formal education in information technology, software engineering, and AI
            engineering.
          </p>
        </header>
        <ol className="education-list">
          {education.map((record, index) => (
            <li className="education-record" key={record.degree}>
              <span className="education-index">
                {String(index + 1).padStart(2, "0")}
              </span>
              <div>
                <p className="card-kicker">{record.completed}</p>
                <h2>{record.degree}</h2>
                {record.focus && <p className="education-focus">{record.focus}</p>}
                <p className="muted">{record.school}</p>
              </div>
            </li>
          ))}
        </ol>
      </main>
    </>
  );
}
