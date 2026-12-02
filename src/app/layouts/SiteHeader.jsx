import { useEffect, useState } from "react";
import { VscClose, VscGrabber } from "react-icons/vsc";
import { Link } from "react-router-dom";
import ThemeToggle from "../../shared/components/ThemeToggle";
import { brandName } from "../../shared/config/brand";
import { socialProfiles } from "../../shared/config/socialProfiles";
import "./SiteHeader.css";

const SiteHeader = () => {
  const [isOpen, setIsOpen] = useState(false);

  const handleToggle = () => {
    setIsOpen((current) => !current);
  };

  useEffect(() => {
    document.body.classList.toggle("ovhidden", isOpen);
    return () => document.body.classList.remove("ovhidden");
  }, [isOpen]);

  return (
    <>
      <header className="fixed-top site__header">
        <div className="d-flex align-items-center justify-content-between">
          <Link className="navbar-brand nav_ac" to="/">
            {brandName}
          </Link>
          <div className="d-flex align-items-center">
            <ThemeToggle />
            <button
              type="button"
              className="menu__button nav_ac"
              onClick={handleToggle}
              aria-label={
                isOpen ? "Close navigation menu" : "Open navigation menu"
              }
              aria-expanded={isOpen}
              aria-controls="site-navigation"
            >
              {isOpen ? <VscClose /> : <VscGrabber />}
            </button>
          </div>
        </div>

        <div
          id="site-navigation"
          className={`site__navigation ${isOpen ? "menu__opend" : ""}`}
        >
          <div className="bg__menu h-100">
            <div className="menu__wrapper">
              <div className="menu__container p-3">
                <ul className="the_menu">
                  <li className="menu_item ">
                    <Link onClick={handleToggle} to="/" className="my-3">
                      Home
                    </Link>
                  </li>
                  <li className="menu_item">
                    <Link
                      onClick={handleToggle}
                      to="/portfolio"
                      className="my-3"
                    >
                      Projects
                    </Link>
                  </li>
                  <li className="menu_item">
                    <Link onClick={handleToggle} to="/about" className="my-3">
                      About
                    </Link>
                  </li>
                  <li className="menu_item">
                    <Link onClick={handleToggle} to="/contact" className="my-3">
                      Contact
                    </Link>
                  </li>
                  <li className="menu_item">
                    <Link onClick={handleToggle} to="/resume" className="my-3">
                      Resume
                    </Link>
                  </li>
                  <li className="menu_item">
                    <Link onClick={handleToggle} to="/ai" className="my-3">
                      NazborgAI
                    </Link>
                  </li>
                </ul>
              </div>
            </div>
          </div>
          <div className="menu_footer d-flex flex-column flex-md-row justify-content-between align-items-md-center position-absolute w-100 p-3">
            <div className="d-flex">
              <a href={socialProfiles.linkedin}>LinkedIn</a>
              <a href={socialProfiles.github}>Github</a>
            </div>
            <p className="copyright m-0">copyright {brandName}</p>
          </div>
        </div>
      </header>
      <div className="br-top"></div>
      <div className="br-bottom"></div>
      <div className="br-left"></div>
      <div className="br-right"></div>
    </>
  );
};

export default SiteHeader;
