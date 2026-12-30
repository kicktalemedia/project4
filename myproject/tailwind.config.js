/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./lodge/templates/**/*.html",
    "./lodge/static/lodge/js/**/*.js",
  ],
  theme: {
    extend: {
      colors: {
        lodge: {
          ink: "#20332d",
          green: "#315b4b",
          gold: "#c59b62",
          cream: "#f7f4ed",
        },
      },
      fontFamily: {
        display: ["Georgia", "serif"],
      },
    },
  },
  plugins: [],
};
