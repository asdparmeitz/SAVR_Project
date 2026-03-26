/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        savr: {
          indigo: '#6366f1',
          red: '#ef4444',
          green: '#22c55e',
          amber: '#f59e0b',
          orange: '#f97316',
          slate: '#94a3b8',
        },
      },
    },
  },
  plugins: [],
}
