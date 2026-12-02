import { Navigate, Route, Routes } from "react-router-dom";
import { AboutPage } from "../../features/about/presentation/AboutPage";
import { AssistantPage } from "../../features/ai-assistant/presentation/AssistantPage";
import { askPortfolioAssistant } from "../../features/ai-assistant/infrastructure/assistantApi";
import { ContactPage } from "../../features/contact/presentation/ContactPage";
import { sendContactMessage } from "../../features/contact/infrastructure/emailJsAdapter";
import { EducationPage } from "../../features/education/presentation/EducationPage";
import { ExpertisePage } from "../../features/expertise/presentation/ExpertisePage";
import { HomePage } from "../pages/HomePage";
import { ProjectDetailPage } from "../../features/projects/presentation/ProjectDetailPage";
import { ProjectsPage } from "../../features/projects/presentation/ProjectsPage";
import { ResumePage } from "../../features/resume/presentation/ResumePage";

function NotFoundPage() {
  return (
    <main className="page-wrap not-found">
      <p className="eyebrow">404 · Page not found</p>
      <h1>This page is not part of the portfolio.</h1>
      <a className="button button-primary" href="/">
        Return home
      </a>
    </main>
  );
}

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/about" element={<AboutPage />} />
      <Route path="/projects" element={<ProjectsPage />} />
      <Route path="/projects/:slug" element={<ProjectDetailPage />} />
      <Route path="/expertise" element={<ExpertisePage />} />
      <Route path="/education" element={<EducationPage />} />
      <Route
        path="/ai-assistant"
        element={<AssistantPage askAssistant={askPortfolioAssistant} />}
      />
      <Route
        path="/contact"
        element={<ContactPage sendMessage={sendContactMessage} />}
      />
      <Route path="/resume" element={<ResumePage />} />
      <Route path="/portfolio" element={<Navigate to="/projects" replace />} />
      <Route path="/ai" element={<Navigate to="/ai-assistant" replace />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
