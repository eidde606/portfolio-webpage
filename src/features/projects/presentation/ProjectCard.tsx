import { Link } from "react-router-dom";
import type { Project } from "../content/projects";

type ProjectCardProps = {
  project: Project;
};

export function ProjectCard({ project }: ProjectCardProps) {
  return (
    <article className="project-card">
      <Link
        className="project-card-link"
        to={`/projects/${project.slug}`}
        aria-label={`Read case study: ${project.title}`}
      >
        {project.image ? (
          <img
            className="project-image"
            src={project.image}
            alt={project.imageAlt ?? ""}
            loading="lazy"
          />
        ) : (
          <div className="project-art" aria-hidden="true">
            <span className="project-art-label">CASE STUDY</span>
            <span className="project-art-title">
              {project.title.split(" ").slice(0, 2).join(" ")}
            </span>
            <span className="project-art-stack">
              {project.stack.slice(0, 3).join(" · ")}
            </span>
          </div>
        )}
        <div className="project-card-content">
          <div className="project-card-meta">
            <span className="project-status">{project.status}</span>
            <span aria-hidden="true">↗</span>
          </div>
          <h3>{project.title}</h3>
          <p>{project.summary}</p>
          <div className="tag-list">
            {project.stack.slice(0, 4).map((technology) => (
              <span className="tag" key={technology}>
                {technology}
              </span>
            ))}
          </div>
        </div>
      </Link>
    </article>
  );
}
