/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        primary: '#10b981',
        primaryDark: '#059669',
        darkBg: '#0f172a',
        cardBg: '#1e293b',
      }
    }
  },
  plugins: [],
}
