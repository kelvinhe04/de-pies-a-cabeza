import { defineConfig } from 'vite';

export default defineConfig({
  // rutas relativas: funciona igual en local y en kelvinhe04.github.io/de-pies-a-cabeza/
  base: './',
  build: { target: 'es2022' },
});
