import { defineConfig } from 'vite';

// Relative base so the build runs from any folder, including an itch.io HTML upload.
export default defineConfig({
  base: './',
  build: { assetsInlineLimit: 0, target: 'es2022' },
});
