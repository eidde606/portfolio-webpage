import type { ReactNode } from "react";
import { Link, useParams } from "react-router-dom";
import { PageMeta } from "../../../shared/components/PageMeta";
import { projects } from "../content/projects";

function ProjectSection({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="case-section">
      <h2>{title}</h2>
      {children}
    </section>
  );
}

export function ProjectDetailPage() {
  const { slug } = useParams();
  const project = projects.find((item) => item.slug === slug);

  if (!project) {
    return (
      <main className="page-wrap page-content not-found">
        <p className="eyebrow">Project not found</p>
        <h1>This case study is not available.</h1>
        <Link className="button button-secondary" to="/projects">
          Back to projects
        </Link>
      </main>
    );
  }

  return (
    <>
      <PageMeta
        title={project.title}
        description={project.summary}
        path={`/projects/${project.slug}`}
      />
      <main className="page-wrap page-content case-study">
        <Link className="back-link" to="/projects">
          <span aria-hidden="true">←</span> All projects
        </Link>
        <header className="case-header">
          <p className="eyebrow">{project.status}</p>
          <h1>{project.title}</h1>
          <p className="page-intro">{project.summary}</p>
          <div className="tag-list">
            {project.stack.map((technology) => (
              <span className="tag" key={technology}>
                {technology}
              </span>
            ))}
          </div>
          {project.image && (
            <img
              className="case-image"
              src={project.image}
              alt={project.imageAlt ?? ""}
            />
          )}
          {project.publicUrl && (
            <a
              className="text-link case-project-link"
              href={project.publicUrl}
              target="_blank"
              rel="noreferrer"
            >
              Open project link <span aria-hidden="true">↗</span>
            </a>
          )}
        </header>

        <aside className="evidence-note" aria-label="Project evidence note">
          <span className="card-kicker">Evidence &amp; status</span>
          <p>{project.evidenceNote}</p>
        </aside>

        <div className="case-grid">
          <ProjectSection title="Problem">
            <p>{project.problem}</p>
          </ProjectSection>
          <ProjectSection title="Solution approach">
            <p>{project.approach}</p>
          </ProjectSection>
          <ProjectSection title="Architecture">
            <p>{project.architecture}</p>
          </ProjectSection>
          <ProjectSection title="Engineering decisions">
            <p>{project.tradeoffs}</p>
          </ProjectSection>
          <ProjectSection title="Implemented or documented">
            <ul>
              {project.implemented.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
            {project.planned.length > 0 && (
              <>
                <h3>Planned or not yet verified</h3>
                <ul>
                  {project.planned.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </>
            )}
          </ProjectSection>
          <ProjectSection title="Testing &amp; security">
            <p>{project.testing}</p>
            <p>{project.security}</p>
          </ProjectSection>
        </div>
      </main>
    </>
  );
}
