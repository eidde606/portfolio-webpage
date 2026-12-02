import { PageMeta } from "../../../shared/components/PageMeta";
import { additionalProjects, featuredProjects } from "../content/projects";
import { ProjectCard } from "./ProjectCard";

export function ProjectsPage() {
  return (
    <>
      <PageMeta
        title="Projects"
        description="Selected software engineering projects, architecture decisions, and implementation status."
        path="/projects"
      />
      <main className="page-wrap page-content">
        <header className="page-heading">
          <p className="eyebrow">Selected work</p>
          <h1>Projects &amp; case studies</h1>
          <p className="page-intro">
            A look at software projects, the problems they address, and the engineering
            decisions behind them. Project status and evidence boundaries are stated
            clearly.
          </p>
        </header>
        <section aria-labelledby="featured-projects-title">
          <div className="section-heading compact-heading">
            <h2 id="featured-projects-title">Featured case studies</h2>
            <span className="section-count">04</span>
          </div>
          <div className="project-grid">
            {featuredProjects.map((project) => (
              <ProjectCard key={project.slug} project={project} />
            ))}
          </div>
        </section>
        <section className="additional-projects" aria-labelledby="more-projects-title">
          <div className="section-heading compact-heading">
            <h2 id="more-projects-title">Additional projects</h2>
            <span className="section-count">
              {String(additionalProjects.length).padStart(2, "0")}
            </span>
          </div>
          <div className="project-grid">
            {additionalProjects.map((project) => (
              <ProjectCard key={project.slug} project={project} />
            ))}
          </div>
        </section>
      </main>
    </>
  );
}
