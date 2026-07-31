const { FlatCompat } = require("@eslint/eslintrc");

const compat = new FlatCompat({
  baseDirectory: __dirname,
});

module.exports = [
  ...compat.extends("next/core-web-vitals", "next/typescript"),
  {
    // Tooling/config files (CommonJS by necessity, or auto-generated) are not
    // application source — lint the app code under src/ and tests/, not these.
    ignores: [
      ".next/**",
      "node_modules/**",
      "playwright-report/**",
      "next-env.d.ts",
      "jest.config.js",
      "jest.setup.js",
      "eslint.config.js",
      "playwright.config.ts",
    ],
  },
];
