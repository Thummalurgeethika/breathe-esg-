/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        esg: {
          50: "#e9fff9",
          100: "#c8fff0",
          200: "#8fffe0",
          300: "#4ff7cb",
          400: "#1fe0b0",
          500: "#08c19a",
          600: "#059a7c",
          700: "#067a66",
          800: "#085f52",
          900: "#074c43"
        }
      },
      boxShadow: {
        soft: "0 10px 30px rgba(0,0,0,0.15)"
      },
      backdropBlur: {
        xs: "2px"
      }
    }
  },
  plugins: []
};

