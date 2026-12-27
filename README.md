# De pies a cabeza

Outfits completos para hombre y mujer, por ocasión, con las tiendas de Panamá donde se consigue cada prenda.

**Página:** https://kelvinhe04.github.io/de-pies-a-cabeza/

## Qué hace

- **Probador.** Una persona de cuerpo entero a la que se le cambia lo de arriba, lo de abajo o los zapatos, con flechas, deslizando o eligiendo un color. Al lado salen las tiendas, los precios y el total.
- **Ocasiones.** Doce situaciones, de la universidad a una boda, con un outfit de hombre y uno de mujer (playa solo tiene el de hombre).
- **Una prenda, varias vueltas.** Se elige una prenda y salen seis outfits distintos que la usan.
- **Dónde comprar.** Tiendas, centros comerciales y enlaces.

Cada outfit tiene su propio enlace, por ejemplo `#h/guayabera-blanca/lino-beige/alpargata-camel`.

## Cómo está hecho

Vite y JavaScript sin framework. Cada persona son tres imágenes transparentes apiladas (zapatos, abajo y arriba), así que con 70 imágenes salen más de 1,600 outfits sin tener una foto de cada uno.

| Archivo | Para qué |
| --- | --- |
| `src/datos.js` | Prendas, colores, tiendas, precios y ocasiones |
| `src/combinar.js` | Qué combina con qué, y el costo |
| `src/figura.js` | Dibuja y cambia las capas |
| `src/main.js` | La página |
| `tools/capas.py` | Recorta las fotos de `fotos/` y crea las capas de `public/capas/` |

Para cambiar un precio o una tienda solo hay que tocar `src/datos.js`, y poner la fecha nueva en `REVISADO`.

## Usarlo

```bash
npm install
npm run dev       # abrir en local
npm run capas     # volver a crear las capas (pide Python)
npm run deploy    # compilar y publicar en GitHub Pages
```

## Sobre las fotos y los precios

Las fotos se hicieron con inteligencia artificial: el hombre tiene la cara del autor y la mujer no existe. La ropa se parece a la de las tiendas, pero no es la misma. Los precios se revisaron el 27 de diciembre de 2026 y pueden cambiar.
