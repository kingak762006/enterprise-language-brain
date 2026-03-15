/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: { 400:'#f07840', 500:'#e8622a', 600:'#c44e1e', 700:'#9b3813' },
        ink:   { 50:'#f7f5f2', 100:'#edeae5', 200:'#d4cfc7', 300:'#b5aea4', 400:'#8c8478', 500:'#635b4f', 600:'#453e34', 700:'#2e2922', 800:'#1a1816', 900:'#0e0c0a' },
      },
      fontFamily: {
        head: ['Syne', 'sans-serif'],
        body: ['"IBM Plex Sans"', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'monospace'],
      },
      animation: {
        'fade-in':  'fadeIn .2s ease',
        'slide-up': 'slideUp .25s ease',
      },
      keyframes: {
        fadeIn:  { from:{ opacity:'0' }, to:{ opacity:'1' } },
        slideUp: { from:{ opacity:'0', transform:'translateY(6px)' }, to:{ opacity:'1', transform:'none' } },
      },
    },
  },
  plugins: [],
}
