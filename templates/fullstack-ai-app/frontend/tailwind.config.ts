import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eefaf6",
          500: "#1f9f75",
          700: "#147458"
        }
      }
    }
  },
  plugins: []
};

export default config;
