import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { brandName } from "../../shared/config/brand";
import { ThemeToggle } from "../../shared/components/ThemeToggle";

const navigation = [
  { label: "Home", to: "/" },
  { label: "About", to: "/about" },
  { label: "Projects", to: "/projects" },
  { label: "Expertise", to: "/expertise" },
  { label: "Education", to: "/education" },
  { label: "AI Assistant", to: "/ai-assistant" },
  { label: "Contact", to: "/contact" },
];

export function SiteHeader() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  function closeMenu() {
    setIsMenuOpen(false);
  }

  return (
    <header className="site-header">
      <div className="site-header-inner">
        <Link className="brand" to="/" aria-label="Eddie Nazario home">
          <span className="brand-mark" aria-hidden="true">
            {brandName}
          </span>
          <span className="brand-name">Eddie Nazario</span>
        </Link>
        <nav
          id="primary-navigation"
          className={`primary-navigation${isMenuOpen ? " is-open" : ""}`}
          aria-label="Main navigation"
        >
          {navigation.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              onClick={closeMenu}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="header-controls">
          <ThemeToggle />
          <button
            className="menu-toggle"
            type="button"
            aria-expanded={isMenuOpen}
            aria-controls="primary-navigation"
            aria-label={isMenuOpen ? "Close navigation menu" : "Open navigation menu"}
            onClick={() => setIsMenuOpen((isOpen) => !isOpen)}
          >
            <span />
            <span />
          </button>
        </div>
      </div>
    </header>
  );
}
