/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./*.{jsx,js}",
    "./components/**/*.{jsx,js}",
    "./pages/**/*.{jsx,js}"
  ],
  theme: {
    extend: {
      colors: {
        dark: {
          900: '#0a0a0a',
          800: '#0f1419',
          700: '#1a1f2e',
          600: '#1e293b',
          500: '#334155',
        }
      }
    },
  },
  plugins: [],
}
