/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: '#0B0F1A',
          raised: '#131A2B',
        },
        accent: {
          violet: '#A78BFA',
          emerald: '#34D399',
          amber: '#F59E0B',
          red: '#F87171',
        },
        text: {
          primary: '#E5E7EB',
          muted: '#94A3B8',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        glow: '0 0 40px rgba(167, 139, 250, 0.15)',
        'glow-emerald': '0 0 30px rgba(52, 211, 153, 0.2)',
      },
    },
  },
  plugins: [],
}
