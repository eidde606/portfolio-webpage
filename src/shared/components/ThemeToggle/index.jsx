import { WiMoonAltWaningCrescent4 } from "react-icons/wi";
import { useTheme } from "../../application/ThemeProvider";
import "./ThemeToggle.css";

const ThemeToggle = () => {
  const { toggleTheme } = useTheme();

  return (
    <button
      className="nav_ac theme-toggle"
      type="button"
      aria-label="Toggle color theme"
      onClick={toggleTheme}
    >
      <WiMoonAltWaningCrescent4 />
    </button>
  );
};

export default ThemeToggle;
