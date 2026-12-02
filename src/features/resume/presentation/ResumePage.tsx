import resumePdf from "../assets/SoftwareEngineer1.pdf";
import { PageMeta } from "../../../shared/components/PageMeta";

export function ResumePage() {
  return (
    <>
      <PageMeta
        title="Résumé"
        description="Download Eddie Nazario's software engineering résumé."
        path="/resume"
      />
      <main className="page-wrap page-content resume-page">
        <header className="page-heading">
          <p className="eyebrow">Résumé</p>
          <h1>Professional background</h1>
          <p className="page-intro">
            The latest résumé PDF currently available in this repository.
          </p>
        </header>
        <div className="resume-download-card">
          <div>
            <span className="card-kicker">PDF document</span>
            <h2>Software engineering résumé</h2>
            <p>
              The uploaded résumé may not include the education completion dates shown
              on this site. Its factual content has been preserved without edits.
            </p>
          </div>
          <a className="button button-primary" href={resumePdf} download>
            Download résumé <span aria-hidden="true">↓</span>
          </a>
        </div>
      </main>
    </>
  );
}
