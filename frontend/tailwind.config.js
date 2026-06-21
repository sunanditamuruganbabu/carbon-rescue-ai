/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#1C1B18",
        paper: "#FAF7F0",
        moss: "#3D5C42",
        clay: "#C4622D",
        // Darker than the original clay (#C4622D, ~3.8:1 on `paper` --
        // fails WCAG AA's 4.5:1 for normal-size text). Use for any
        // small/body-size clay text; the original `clay` is still fine
        // for large text (>=24px) or non-text use (borders, fills).
        "clay-deep": "#A84F22",
        // Darkened from the original sage (#7A8B7F, ~3.4:1 on `paper`,
        // which fails WCAG AA for normal text) to ~5.3:1, which passes.
        // Applies everywhere automatically since every existing
        // `text-sage` usage in this codebase is normal/small-size text.
        sage: "#5C6B60",
        "paper-dim": "#F1ECE1",
      },
      fontFamily: {
        display: ["'Fraunces'", "Georgia", "serif"],
        body: ["'Inter'", "system-ui", "sans-serif"],
        mono: ["'IBM Plex Mono'", "ui-monospace", "monospace"],
      },
    },
  },
  plugins: [],
};
