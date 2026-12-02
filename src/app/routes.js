import { Route, Routes } from "react-router-dom";
import { CSSTransition, TransitionGroup } from "react-transition-group";
import { SocialIcons } from "../shared/components/SocialIcons";
import withRouter from "../shared/hooks/withRouter";
import { assistantUrl } from "../features/ai/infrastructure/assistantConfiguration";
import { AboutPage } from "../features/about/presentation/AboutPage";
import { ContactPage } from "../features/contact/presentation/ContactPage";
import { sendContactMessage } from "../features/contact/infrastructure/emailJsAdapter";
import { HomePage } from "../features/home/presentation/HomePage";
import { PortfolioPage } from "../features/portfolio/presentation/PortfolioPage";
import ResumePage from "../features/resume/presentation/ResumePage";
import AssistantPage from "../features/ai/presentation/AssistantPage";

const AnimatedRoutes = withRouter(({ location }) => (
  <TransitionGroup>
    <CSSTransition
      key={location.key}
      timeout={{
        enter: 400,
        exit: 400,
      }}
      classNames="page"
      unmountOnExit
    >
      <Routes location={location}>
        <Route path="/" element={<HomePage />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="/portfolio" element={<PortfolioPage />} />
        <Route
          path="/contact"
          element={<ContactPage sendMessage={sendContactMessage} />}
        />
        <Route path="/resume" element={<ResumePage />} />
        <Route
          path="/ai"
          element={<AssistantPage assistantUrl={assistantUrl} />}
        />
        <Route path="*" element={<HomePage />} />
      </Routes>
    </CSSTransition>
  </TransitionGroup>
));

function AppRoutes() {
  return (
    <div className="s_c">
      <AnimatedRoutes />
      <SocialIcons />
    </div>
  );
}

export default AppRoutes;
