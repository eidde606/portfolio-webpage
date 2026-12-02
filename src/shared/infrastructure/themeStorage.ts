export type Theme = "dark" | "light";

export function getSavedTheme(): Theme {
  try {
    const savedTheme = window.localStorage.getItem("theme");
    return savedTheme === "light" ? "light" : "dark";
  } catch (error) {
    console.warn("The saved color theme could not be read.", error);
    return "dark";
  }
}

export function saveTheme(theme: Theme): void {
  try {
    window.localStorage.setItem("theme", theme);
  } catch (error) {
    console.warn("The color theme preference could not be saved.", error);
  }
}
