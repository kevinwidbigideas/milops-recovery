/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        base:    '#0A0C0F',
        surface: '#111418',
        border:  '#1E2530',
        danger:  '#FF3B3B',
        warning: '#FFB800',
        success: '#00C853',
        info:    '#00B4D8',
        muted:   '#4A5568',
        text:    '#E2E8F0',
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'monospace'],
        sans: ['Inter', 'sans-serif'],
      },
      animation: {
        pulse_fast: 'pulse 1s cubic-bezier(0.4,0,0.6,1) infinite',
        flash:      'flash 0.5s ease-in-out',
      },
      keyframes: {
        flash: {
          '0%,100%': { opacity: 1 },
          '50%':     { opacity: 0.2 },
        }
      }
    },
  },
  plugins: [],
}
