import { expertiseGroups } from "../content/expertise";
import { PageMeta } from "../../../shared/components/PageMeta";

const evidenceLabels = {
  "project-work": "Used in project work",
  "current-focus": "Current focus",
};

export function ExpertisePage() {
  return (
    <>
      <PageMeta
        title="Technical Expertise"
        description="Software engineering, full-stack development, backend systems, and AI engineering areas of focus."
        path="/expertise"
      />
      <main className="page-wrap page-content">
        <header className="page-heading">
          <p className="eyebrow">Technical expertise</p>
          <h1>Engineering first. Technology second.</h1>
          <p className="page-intro">
            Technologies are tools for solving engineering problems. The labels below
            distinguish areas used in project work from current learning and
            implementation focus; they are not proficiency scores.
          </p>
          <div className="evidence-legend">
            <span>
              <span className="legend-dot legend-demonstrated" />
              Used in project work
            </span>
            <span>
              <span className="legend-dot legend-current" />
              Current focus
            </span>
          </div>
        </header>
        <div className="expertise-grid">
          {expertiseGroups.map((group) => (
            <article className="expertise-card" key={group.title}>
              <div className="expertise-card-header">
                <span className="card-kicker">{group.title}</span>
                <span className={`evidence-label ${group.evidence}`}>
                  <span className="legend-dot" />
                  {evidenceLabels[group.evidence]}
                </span>
              </div>
              <p>{group.description}</p>
              <div className="tag-list">
                {group.technologies.map((technology) => (
                  <span className="tag" key={technology}>
                    {technology}
                  </span>
                ))}
              </div>
            </article>
          ))}
        </div>
      </main>
    </>
  );
}
