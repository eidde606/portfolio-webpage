export const themeStorage = {
  getTheme() {
    return window.localStorage.getItem("theme");
  },
  setTheme(theme) {
    if (theme) {
      window.localStorage.setItem("theme", theme);
    } else {
      window.localStorage.removeItem("theme");
    }
  },
};
