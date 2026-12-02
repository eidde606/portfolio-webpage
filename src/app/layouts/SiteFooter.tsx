import { Link } from "react-router-dom";
import { SocialIcons } from "../../shared/components/SocialIcons";

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="site-footer-inner">
        <Link className="footer-brand" to="/">
          Eddie Nazario
        </Link>
        <p>Building software. Engineering intelligence.</p>
        <div className="footer-actions">
          <SocialIcons />
          <Link to="/contact">Contact</Link>
        </div>
        <small>© {new Date().getFullYear()} Eddie Nazario</small>
      </div>
    </footer>
  );
}
