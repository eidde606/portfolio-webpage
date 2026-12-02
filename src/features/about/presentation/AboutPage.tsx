import { PageMeta } from "../../../shared/components/PageMeta";
import { profile } from "../content/profile";

export function AboutPage() {
  return (
    <>
      <PageMeta
        title="About"
        description="About Eddie Nazario, a software engineer focused on intelligent applications and maintainable software."
        path="/about"
      />
      <main className="page-wrap page-content">
        <header className="page-heading">
          <p className="eyebrow">About</p>
          <h1>Software engineering with a practical point of view.</h1>
          <p className="page-intro">{profile.summary}</p>
        </header>
        <div className="about-layout">
          <section className="about-copy">
            <h2>How I approach the work</h2>
            <p>{profile.background}</p>
            <p>
              {profile.approach} Programming languages and frameworks are tools; the
              important work is making clear decisions, keeping responsibilities
              understandable, and validating that the software does what it promises.
            </p>
            <p>
              In AI-enabled applications, I focus on grounded information, reviewable
              outputs, and clear boundaries around what a model can do.
            </p>
          </section>
          <aside className="about-aside">
            <span className="card-kicker">Areas of focus</span>
            <ul className="focus-list">
              <li>Full-stack application development</li>
              <li>Backend systems and API design</li>
              <li>AI application integration</li>
              <li>Software architecture and testing</li>
              <li>Secure, maintainable software</li>
            </ul>
          </aside>
        </div>
      </main>
    </>
  );
}
