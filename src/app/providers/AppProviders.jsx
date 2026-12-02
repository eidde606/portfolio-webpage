import { HelmetProvider } from "react-helmet-async";
import { ThemeProvider } from "../../shared/application/ThemeProvider";
import { themeStorage } from "../../shared/infrastructure/themeStorage";

export default function AppProviders({ children }) {
  return (
    <HelmetProvider>
      <ThemeProvider storage={themeStorage}>{children}</ThemeProvider>
    </HelmetProvider>
  );
}
