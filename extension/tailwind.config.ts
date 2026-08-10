import type { Config } from "tailwindcss";

export default {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        main: {
          DEFAULT: "#ff914d",
          foreground: "#000000",
        },
        background: "#fde8d4",
        "secondary-background": "#ffffff",
        foreground: "#000000",
        border: "#000000",
        muted: {
          DEFAULT: "#5c4a3a",
          foreground: "#000000",
        },
      },
      borderRadius: {
        base: "5px",
      },
      boxShadow: {
        shadow: "4px 4px 0px 0px #000000",
        panel: "6px 6px 0px 0px #000000",
      },
      fontFamily: {
        sans: [
          "Inter",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "Roboto",
          "sans-serif",
        ],
      },
      animation: {
        "fade-in": "fadeIn 0.2s ease-out",
        "slide-in": "slideIn 0.25s ease-out",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        slideIn: {
          "0%": { transform: "translateX(16px)", opacity: "0" },
          "100%": { transform: "translateX(0)", opacity: "1" },
        },
      },
    },
  },
  plugins: [],
} satisfies Config;
