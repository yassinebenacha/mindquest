/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Palette RPG sombre et mystique
        mystic: {
          50: '#f0e7ff',
          100: '#d4bfff',
          200: '#b794ff',
          300: '#9b6aff',
          400: '#8040ff',
          500: '#6a1bff',
          600: '#5a00e6',
          700: '#4800b3',
          800: '#360080',
          900: '#24004d',
          950: '#12002b',
        },
        ember: {
          400: '#ff7e5f',
          500: '#ff6347',
          600: '#e5533a',
        },
        forest: {
          400: '#4ade80',
          500: '#22c55e',
          600: '#16a34a',
        },
        ocean: {
          400: '#60a5fa',
          500: '#3b82f6',
          600: '#2563eb',
        },
      },
      fontFamily: {
        display: ['Cinzel', 'serif'],
        body: ['Inter', 'sans-serif'],
      },
      animation: {
        'glow': 'glow 2s ease-in-out infinite alternate',
        'float': 'float 3s ease-in-out infinite',
        'pulse-slow': 'pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'shimmer': 'shimmer 2s linear infinite',
      },
      keyframes: {
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(106, 27, 255, 0.5), 0 0 20px rgba(106, 27, 255, 0.2)' },
          '100%': { boxShadow: '0 0 20px rgba(106, 27, 255, 0.8), 0 0 60px rgba(106, 27, 255, 0.4)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-10px)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
      },
    },
  },
  plugins: [],
}
