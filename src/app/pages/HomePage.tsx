import { Link } from "react-router-dom";
import { education } from "../../features/education/public";
import { featuredProjects, ProjectCard } from "../../features/projects/public";
import { expertiseGroups } from "../../features/expertise/public";
import { PageMeta } from "../../shared/components/PageMeta";
import { introData } from "../../features/home/content/intro";

export function HomePage() {
  const featuredEducation = education.slice(0, 2);

  return (
    <>
      <PageMeta
        title="Software Engineer"
        description="Software engineer specializing in intelligent applications, scalable backend systems, and AI integration."
        path="/"
      />
      <main>
        <section className="hero page-wrap" aria-labelledby="hero-title">
          <div className="hero-copy">
            <p className="eyebrow">
              <span className="status-dot" aria-hidden="true" />
              Software Engineer · AI Engineering
            </p>
            <h1 id="hero-title">{introData.title}</h1>
            <p className="hero-description">{introData.description}</p>
            <div className="hero-actions">
              <Link className="button button-primary" to="/projects">
                Explore projects
                <span aria-hidden="true">↗</span>
              </Link>
              <Link className="button button-secondary" to="/resume">
                Download résumé
              </Link>
              <Link className="button button-quiet" to="/contact">
                Contact me
              </Link>
            </div>
            <Link className="hero-assistant-link" to="/ai-assistant">
              Ask my AI assistant <span aria-hidden="true">→</span>
            </Link>
          </div>
          <div
            className="hero-visual"
            role="img"
            aria-label="Engineering workflow: understand, design, build, and evaluate"
          >
            <div className="visual-orbit orbit-one" />
            <div className="visual-orbit orbit-two" />
            <div className="visual-core">
              <span className="visual-core-label">ENGINEERING</span>
              <span className="visual-core-title">Thoughtful by design</span>
              <span className="visual-core-caption">
                Systems · software · intelligence
              </span>
            </div>
            <div className="visual-node node-top">Understand</div>
            <div className="visual-node node-right">Design</div>
            <div className="visual-node node-bottom">Build</div>
            <div className="visual-node node-left">Evaluate</div>
            <span className="visual-crosshair crosshair-one" aria-hidden="true" />
            <span className="visual-crosshair crosshair-two" aria-hidden="true" />
          </div>
          <div className="hero-proof" aria-label="Engineering focus areas">
            <span>Full-stack development</span>
            <span>Backend systems</span>
            <span>AI application integration</span>
          </div>
        </section>

        <section className="section page-wrap" aria-labelledby="education-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">Foundation</p>
              <h2 id="education-title">Education &amp; qualifications</h2>
            </div>
            <Link className="text-link" to="/education">
              View education <span aria-hidden="true">→</span>
            </Link>
          </div>
          <div className="education-preview-grid">
            {featuredEducation.map((record) => (
              <article className="education-preview-card" key={record.degree}>
                <span className="card-kicker">{record.completed}</span>
                <h3>{record.degree}</h3>
                {record.focus && <p>{record.focus}</p>}
                <span className="muted">{record.school}</span>
              </article>
            ))}
            <article className="education-note-card">
              <span className="card-kicker">Engineering mindset</span>
              <p>
                Formal study in software engineering and AI, paired with hands-on
                application development.
              </p>
              <Link className="text-link" to="/about">
                How I work <span aria-hidden="true">→</span>
              </Link>
            </article>
          </div>
        </section>

        <section className="section section-tinted" aria-labelledby="projects-title">
          <div className="page-wrap">
            <div className="section-heading">
              <div>
                <p className="eyebrow">Selected work</p>
                <h2 id="projects-title">Engineering in practice</h2>
              </div>
              <Link className="text-link" to="/projects">
                All projects <span aria-hidden="true">→</span>
              </Link>
            </div>
            <div className="project-grid">
              {featuredProjects.map((project) => (
                <ProjectCard key={project.slug} project={project} />
              ))}
            </div>
          </div>
        </section>

        <section className="section page-wrap" aria-labelledby="expertise-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">Technical expertise</p>
              <h2 id="expertise-title">Tools in service of the problem</h2>
            </div>
            <Link className="text-link" to="/expertise">
              Explore expertise <span aria-hidden="true">→</span>
            </Link>
          </div>
          <div className="expertise-preview-grid">
            {expertiseGroups.slice(0, 3).map((group) => (
              <article className="expertise-preview-card" key={group.title}>
                <span className="card-kicker">{group.title}</span>
                <p>{group.description}</p>
                <div className="tag-list">
                  {group.technologies.slice(0, 4).map((technology) => (
                    <span className="tag" key={technology}>
                      {technology}
                    </span>
                  ))}
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="section section-tinted" aria-labelledby="philosophy-title">
          <div className="page-wrap philosophy-layout">
            <div>
              <p className="eyebrow">Engineering philosophy</p>
              <h2 id="philosophy-title">Make the useful thing clear.</h2>
            </div>
            <div className="philosophy-copy">
              <p>
                Good engineering starts with the problem, not the framework. I favor
                clear boundaries, small understandable components, and decisions that
                are easy to test and explain.
              </p>
              <p>
                AI belongs where it makes an application more useful. Its output should
                be grounded, evaluated, and reviewable by people.
              </p>
              <Link className="text-link" to="/about">
                Read my approach <span aria-hidden="true">→</span>
              </Link>
            </div>
          </div>
        </section>

        <section className="section page-wrap assistant-callout">
          <div>
            <p className="eyebrow">Portfolio assistant</p>
            <h2>Ask about my work, projects, or engineering approach.</h2>
            <p>
              The assistant is designed to answer from curated portfolio information and
              cite its sources.
            </p>
          </div>
          <Link className="button button-primary" to="/ai-assistant">
            Ask the assistant <span aria-hidden="true">→</span>
          </Link>
        </section>

        <section className="contact-banner" aria-labelledby="contact-title">
          <div className="page-wrap contact-banner-inner">
            <div>
              <p className="eyebrow">Start a conversation</p>
              <h2 id="contact-title">Let’s build something thoughtful.</h2>
            </div>
            <Link className="button button-primary" to="/contact">
              Get in touch <span aria-hidden="true">→</span>
            </Link>
          </div>
        </section>
      </main>
    </>
  );
}
