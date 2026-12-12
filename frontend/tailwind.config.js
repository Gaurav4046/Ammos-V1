/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './styles/**/*.css',
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#050B14',
          900: '#08111F', // Primary Deep Navy
          850: '#0D192E', // Surface Navy
          800: '#112240', // Card Navy
          750: '#1A2D4D', // Surface Light
          700: '#23385D', // Border Subtle
          600: '#324B75',
        },
        gold: {
          50: '#FDFBF0',
          100: '#FAF3D1',
          200: '#F5E5A3',
          300: '#F0D474',
          400: '#E5C148',
          500: '#D4AF37', // Luxury Gold Primary Accent
          600: '#B89327',
          700: '#94731B',
          800: '#705413',
          900: '#4D380A',
        },
        slate: {
          900: '#0F172A',
          800: '#1E293B',
          700: '#334155',
          600: '#475569',
          500: '#64748B',
          400: '#94A3B8',
          300: '#CBD5E1',
          200: '#E2E8F0',
          100: '#F1F5F9',
        }
      },
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      boxShadow: {
        'gold-glow': '0 0 20px rgba(212, 175, 55, 0.25)',
        'gold-glow-lg': '0 0 35px rgba(212, 175, 55, 0.4)',
        'navy-card': '0 10px 30px -10px rgba(2, 12, 27, 0.7)',
      },
      backgroundImage: {
        'gold-gradient': 'linear-gradient(135deg, #F5E5A3 0%, #D4AF37 50%, #AA7C11 100%)',
        'navy-radial': 'radial-gradient(ellipse at top, #0D192E 0%, #08111F 60%, #050B14 100%)',
      }
    },
  },
  plugins: [],
};
