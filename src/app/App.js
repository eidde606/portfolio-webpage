import React, { useEffect } from "react";
import "bootstrap/dist/css/bootstrap.min.css";
import {
  BrowserRouter as Router,
  useLocation,
} from "react-router-dom";
import withRouter from "../shared/hooks/withRouter";
import AppProviders from "./providers/AppProviders";
import AppRoutes from "./routes";
import SiteHeader from "./layouts/SiteHeader";
import "./App.css";

function _ScrollToTop(props) {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return props.children;
}
const ScrollToTop = withRouter(_ScrollToTop);

export default function App() {
  return (
    <AppProviders>
      <Router basename={process.env.PUBLIC_URL}>
        <ScrollToTop>
          <SiteHeader />
          <AppRoutes />
        </ScrollToTop>
      </Router>
    </AppProviders>
  );
}
