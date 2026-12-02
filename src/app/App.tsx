import { BrowserRouter, useLocation } from "react-router-dom";
import { useEffect } from "react";
import { AppRoutes } from "./routing/AppRoutes";
import { SiteFooter } from "./layouts/SiteFooter";
import { SiteHeader } from "./layouts/SiteHeader";
import { AppProviders } from "./providers/AppProviders";

function ScrollToTop() {
  const { pathname } = useLocation();

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [pathname]);

  return null;
}

export default function App() {
  return (
    <AppProviders>
      <BrowserRouter>
        <ScrollToTop />
        <div className="site-shell">
          <SiteHeader />
          <AppRoutes />
          <SiteFooter />
        </div>
      </BrowserRouter>
    </AppProviders>
  );
}
