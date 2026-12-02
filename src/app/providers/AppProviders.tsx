import type { ReactNode } from "react";
import { HelmetProvider } from "react-helmet-async";
import { ThemeProvider } from "../../shared/application/ThemeProvider";

export function AppProviders({ children }: { children: ReactNode }) {
  return (
    <HelmetProvider>
      <ThemeProvider>{children}</ThemeProvider>
    </HelmetProvider>
  );
}
