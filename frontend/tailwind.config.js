/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          900: '#0A1628',
          800: '#0F223D',
          700: '#163156',
        },
        electric: {
          500: '#2563EB',
          600: '#1D4ED8',
          400: '#3B82F6',
        },
        cyanaccent: {
          400: '#22D3EE',
          500: '#06B6D4',
        },
      },
    },
  },
  plugins: [],
}
