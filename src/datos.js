// Prendas, tiendas y looks. Los precios se revisaron en la web de cada tienda en la fecha de abajo.
export const REVISADO = '27 de diciembre de 2026';

const st = (ruta, n, p, ...c) => ({ t: "Steven's", n, p, c, u: `https://stevens.com.pa/${ruta}.html` });
const tm = (ruta, n, p, ...c) => ({ t: 'Tommy Hilfiger', n, p, c, u: `https://pa.tommy.com/${ruta}/p` });
const fx = (ruta, n, p, ...c) => ({ t: 'Felix', n, p, c, u: `https://felix.com.pa/products/${ruta}` });
const vn = (ruta, n, p, ...c) => ({ t: 'Vans', n, p, c, u: `https://vans.com.pa/products/${ruta}` });
const ad = (ruta, n, p, ...c) => ({ t: 'adidas', n, p, c, u: `https://www.adidas.pa/${ruta}/p` });
// tiendas en las que solo se enlaza la seccion, sin precio
const za = (n, ruta = '') => ({ t: 'Zara', n, u: `https://www.zara.com/pa/${ruta}` });
const tienda = (t, u, n) => ({ t, n, u });
const az = (busca) => ({ t: 'Amazon', n: 'Buscar parecidas', u: `https://www.amazon.com/s?k=${busca.replaceAll(' ', '+')}` });

/*  basta: borde inferior del torso (x, y en la foto de 896 x 1776); lo de abajo se recorta ahi.
    ruedo: altura del ruedo del pantalon. pide: altura a la que el zapato necesita ese ruedo.   */
export const PRENDAS = {
  h: {
    arriba: [
      {
        id: 'camiseta', nombre: 'Camiseta básica',
        colores: { blanca: ['Blanca', '#f4f4f5'], negra: ['Negra', '#26272b'], marino: ['Azul marino', '#27324a'], terracota: ['Terracota', '#b4573a'] },
        basta: [[289, 853], [590, 857]],
        tiendas: [
          vn('30096131-camiseta-chest-vans-para-hombre-color-blanco', 'Camiseta Chest', 25.99, 'blanca'),
          vn('30096136-camiseta-caballero-para-hombre-color-negro', 'Camiseta negra', 20.99, 'negra'),
          tm('camiseta-para-hombre-mc-dm0dm04410-100', 'Camiseta manga corta', 34.9, 'blanca'),
          tm('camiseta-para-hombre-mc-dm0dm04410-078', 'Camiseta manga corta', 34.9, 'negra'),
          tm('camiseta-para-hombre-mc-dm0dm04410-002', 'Camiseta manga corta', 34.9, 'marino'),
          az('camiseta basica hombre'),
        ],
      },
      {
        id: 'camisa', nombre: 'Camisa de vestir',
        colores: { celeste: ['Celeste', '#a9bfdc'], blanca: ['Blanca', '#f1f3f5'], rosada: ['Rosada', '#e7bcc0'] },
        tiendas: [
          st('camisa-manga-larga-para-caballero-e1001140328', 'Camisa Denim & Flower', 19.79, 'celeste'),
          st('camisa-formal-manga-larga-para-caballero-e1000895706', 'Camisa formal Ted Lapidus', 19.99, 'blanca'),
          tm('camisa-oxford-de-corte-regular-dm0dm21298c3q', 'Camisa Oxford', 69.9, 'celeste'),
          tm('camisa-oxford-de-corte-regular-dm0dm21298ybl', 'Camisa Oxford', 69.9, 'blanca'),
          tm('camisa-oxford-de-rayas-dm0dm22790tou', 'Camisa Oxford de rayas', 64.9, 'rosada'),
        ],
        extra: ['La correa', st('correa-para-caballero-e1001109805', 'Correa de cuero Vélez', 32.99)],
      },
      {
        id: 'guayabera', nombre: 'Guayabera',
        colores: { blanca: ['Blanca', '#efeeea'], celeste: ['Celeste', '#a8bccb'], arena: ['Arena', '#d3bd98'] },
        basta: [[284, 856], [400, 854], [440, 853], [597, 857]],
        tiendas: [
          st('guayabera-manga-corta-para-caballero-e1001065731', 'Guayabera Mojito Collection', 29.99, 'blanca'),
          tm('camisa-de-lino-de-corte-regular-dm0dm22761aci', 'Camisa de lino', 69.9, 'arena'),
          za('Camisas de lino', 'es/s-hombre-camisas-lino-l11076.html'),
          az('guayabera hombre lino'),
        ],
      },
      {
        id: 'sobrecamisa', nombre: 'Camisa abierta con camiseta',
        colores: { negra: ['Negra', '#1f1f21'] },
        basta: [[283, 835], [291, 839], [395, 832], [400, 825], [480, 825], [484, 834], [596, 841]],
        tiendas: [
          st('camisa-manga-corta-para-caballero-e1001062819', 'Camisa estampada Jack & Jones', 17.99, 'negra'),
          za('Camisas de manga corta', 'es/man-shirts-short-sleeve-linen-l15572.html'),
          az('camisa manga corta negra cuello cubano hombre'),
        ],
        extra: ['La camiseta', vn('30096136-camiseta-caballero-para-hombre-color-negro', 'Camiseta negra', 20.99)],
      },
      {
        id: 'palmeras', nombre: 'Camisa de palmeras',
        colores: { verde: ['Verde', '#8e9a83'], azul: ['Azul', '#4c6780'], coral: ['Coral', '#c56a52'] },
        basta: [[286, 860], [402, 854], [440, 852], [598, 860]],
        tiendas: [
          st('camisa-manga-corta-para-caballero-e1001071763', 'Camisa de palmeras Jack & Jones', 17.99, 'verde'),
          st('camisa-manga-corta-para-caballero-e1001147915', 'Camisa estampada Jack & Jones', 29.99, 'azul'),
          az('camisa hawaiana hombre palmeras'),
        ],
      },
      {
        id: 'traje', nombre: 'Traje con corbata', solo: ['pantraje', 'vestir', 'jeans'], calza: ['oxford', 'mocasin', 'tenis'],
        colores: { carbon: ['Carbón', '#3b3c40'], marino: ['Azul marino', '#26324d'] },
        basta: [[286, 878], [397, 878], [416, 867], [434, 841], [445, 797], [448, 753], [455, 797], [468, 834], [484, 863], [505, 878], [598, 878]],
        tiendas: [
          st('conjunto-de-saco-formal-para-caballero-e1001065566', 'Saco y pantalón Ted Lapidus', 99.99, 'carbon'),
          st('conjunto-de-saco-formal-para-caballero-e1001065565', 'Saco y pantalón Ted Lapidus', 99.99, 'marino'),
          st('conjunto-de-saco-formal-para-caballero-e1000994048', 'Saco y pantalón Oscar de la Renta', 119.4, 'marino'),
        ],
        extra: ['La camisa', st('camisa-formal-manga-larga-para-caballero-e1000895706', 'Camisa formal Ted Lapidus', 19.99)],
      },
    ],
    abajo: [
      {
        id: 'jeans', nombre: 'Jeans rectos', ruedo: 1556,
        colores: { azul: ['Azul', '#4a6386'], claro: ['Claro', '#8fa6ba'] },
        tiendas: [
          st('jeans-bota-recta-para-caballero-e1001094246', 'Jeans Only & Sons', 29.59, 'azul'),
          st('jeans-bota-recta-para-caballero-e1001125063', 'Jeans Jack & Jones', 36.99, 'claro'),
          tienda('Pull&Bear', 'https://www.pullandbear.com/pa/', 'Sección de jeans'),
        ],
      },
      {
        id: 'vestir', nombre: 'Pantalón de vestir', ruedo: 1514,
        colores: { marino: ['Azul marino', '#2b3348'], arena: ['Arena', '#b9a98d'], oliva: ['Oliva', '#5f6349'] },
        tiendas: [
          st('pantalon-de-vestir-para-caballero-e1001455050', 'Pantalón Kenneth Cole', 59.99, 'arena'),
          tm('pantalon-chino-denton-de-sarga-mw0mw40262rbt', 'Chino Denton', 79.9, 'arena'),
          st('pantalon-de-vestir-para-caballero-e1000849997', 'Pantalón Carven', 32.99, 'negro'),
          za('Pantalones', 'es/s-hombre-pantalones-l11428.html'),
        ],
      },
      {
        id: 'lino', nombre: 'Pantalón de lino', ruedo: 1535,
        colores: { beige: ['Beige', '#c9b697'], blanco: ['Blanco', '#e9e6de'], verde: ['Verde seco', '#7d8a73'] },
        tiendas: [
          za('Look de lino', 'es/man-total-look-linen-l19001.html'),
          st('pantalon-de-vestir-para-caballero-e1001455050', 'Pantalón claro Kenneth Cole', 59.99, 'blanco'),
          az('pantalon de lino hombre'),
        ],
      },
      {
        id: 'jeannegro', nombre: 'Jeans negros', ruedo: 1529,
        colores: { negro: ['Negro', '#222224'] },
        tiendas: [
          st('jeans-bota-recta-para-caballero-e1000837713', 'Jeans Jack & Jones', 29.99, 'negro'),
          tienda('Bershka', 'https://www.bershka.com/pa/', 'Sección de jeans'),
        ],
      },
      {
        id: 'short', nombre: 'Short', piernas: true,
        colores: { oliva: ['Oliva', '#6b6a4c'], marino: ['Azul marino', '#2f3e5a'], arena: ['Arena', '#c4b496'] },
        tiendas: [
          st('bermuda-informal-para-caballero-e1001141644', 'Bermuda Only & Sons', 22.99, 'marino'),
          st('bermuda-para-caballero-e1000872698', 'Bermuda Jack & Jones', 26.99, 'arena'),
          st('bermuda-para-caballero-e1001104628', 'Bermuda Greg Norman', 44.99, 'arena'),
          tienda('Pull&Bear', 'https://www.pullandbear.com/pa/', 'Sección de bermudas'),
        ],
      },
      {
        id: 'pantraje', nombre: 'Pantalón de traje', ruedo: 1533,
        colores: { carbon: ['Carbón', '#3b3c40'], marino: ['Azul marino', '#26324d'] },
        tiendas: [
          st('pantalon-formal-ted-lapidus-e1000628972', 'Pantalón formal Ted Lapidus', 29.99, 'carbon'),
          st('pantalon-de-vestir-para-caballero-e1000849997', 'Pantalón Carven', 32.99, 'negro'),
          za('Pantalones', 'es/s-hombre-pantalones-l11428.html'),
        ],
      },
    ],
    zapatos: [
      {
        id: 'tenis', nombre: 'Tenis blancos', pide: 1550, conShort: true,
        colores: { blanco: ['Blanco', '#f4f4f4'] },
        tiendas: [
          tm('zapatillas-de-tenis-con-panel-texturizado-fm0fm05654ybl-1', 'Tenis con panel', 51.45, 'blanco'),
          vn('30096277-tennis-old-skool-para-hombre-color-blanco', 'Old Skool', 53.19, 'blanco'),
          ad('zapatilla-samba-og-b75806', 'Samba OG', 119.95, 'blanco'),
        ],
      },
      {
        id: 'mocasin', nombre: 'Mocasines', pide: 1512, conShort: true,
        colores: { marron: ['Marrón', '#4a2a20'], negro: ['Negro', '#1d1d20'] },
        tiendas: [
          st('zapatos-mocasines-para-caballero-e1001088304', 'Mocasines Calza Flex', 34.99, 'marron'),
          st('zapatos-formales-para-caballero-e1001134007', 'Mocasines Perry Ellis', 39.99, 'negro'),
          tienda('Aldo', 'https://aldoshoes.com.pa/', 'Zapatos de hombre'),
        ],
      },
      {
        id: 'alpargata', nombre: 'Alpargatas', pide: 1535, conShort: true,
        colores: { camel: ['Camel', '#a98257'] },
        tiendas: [
          za('Zapatos de hombre'),
          az('alpargatas hombre camel'),
        ],
      },
      {
        id: 'botin', nombre: 'Botines', pide: 1523, evita: ['lino'],
        colores: { negro: ['Negro', '#1b1b1c'] },
        tiendas: [
          tienda('Aldo', 'https://aldoshoes.com.pa/', 'Botines de hombre'),
          az('botines chelsea negros hombre'),
        ],
      },
      {
        id: 'sandalia', nombre: 'Sandalias de dos correas', conShort: true, evita: ['vestir', 'pantraje'],
        colores: { marron: ['Marrón', '#5c3b28'] },
        tiendas: [
          st('sandalias-casuales-para-caballero-e1001147753', 'Sandalias Project Cloud', 19.99, 'marron'),
          st('sandalias-casuales-para-caballero-e1001111486', 'Sandalias Nautica', 26.99, 'marron'),
        ],
      },
      {
        id: 'oxford', nombre: 'Zapatos de vestir', pide: 1530, evita: ['lino'],
        colores: { negro: ['Negro', '#19191b'], marron: ['Marrón', '#5a3423'] },
        tiendas: [
          st('zapatos-formales-para-caballero-e1001130111', 'Zapatos formales Ted Lapidus', 34.99, 'negro'),
          st('zapatos-casuales-para-caballero-e1001282826', 'Zapatos Rockport', 76.99, 'marron'),
        ],
      },
    ],
  },
  m: {
    arriba: [
      {
        id: 'camiseta', nombre: 'Camiseta básica',
        colores: { blanca: ['Blanca', '#f4f4f5'], negra: ['Negra', '#26272b'], coral: ['Coral', '#d0634c'] },
        basta: [[300, 826], [315, 816], [346, 795], [398, 745], [535, 742], [568, 760], [620, 790], [640, 796]],
        tiendas: [
          vn('30096104-camiseta-salton-para-mujer-color-negro', 'Camiseta Salton', 29.99, 'negra'),
          tienda('Stradivarius', 'https://www.stradivarius.com/pa/', 'Camisetas básicas'),
          az('camiseta basica mujer'),
        ],
      },
      {
        id: 'blusa', nombre: 'Blusa satinada',
        colores: { marfil: ['Marfil', '#ddd0bf'], esmeralda: ['Esmeralda', '#1f6350'], vino: ['Vino', '#6d2236'] },
        tiendas: [
          st('blusa-manga-larga-para-dama-e1001004953', 'Blusa blanca Jacqueline de Yong', 26.99, 'marfil'),
          st('blusa-manga-larga-para-dama-e1001468707', 'Blusa Bonage', 34.99, 'oliva'),
          fx('esprit-camisa-de-saten-texturizado-con-botones-para-dama', 'Camisa de satén Esprit', 69.99, 'topo'),
          tienda('Massimo Dutti', 'https://www.massimodutti.com/pa/', 'Sección de blusas'),
        ],
      },
      {
        id: 'top', nombre: 'Top acanalado',
        colores: { negro: ['Negro', '#1d1d1f'], blanco: ['Blanco', '#e4e2dd'] },
        tiendas: [
          st('top-para-dama-e1000904741', 'Top Jacqueline de Yong', 6.8, 'blanco'),
          tienda('Bershka', 'https://www.bershka.com/pa/', 'Tops básicos'),
          az('top acanalado cuello cuadrado mujer'),
        ],
      },
    ],
    abajo: [
      {
        id: 'jeans', nombre: 'Jeans rectos',
        colores: { azul: ['Azul', '#4a6a94'], claro: ['Claro', '#93adc3'], crudo: ['Crudo', '#ddd6c8'] },
        tiendas: [
          st('jeans-para-dama-e1001051859', 'Jeans Jordache', 19.99, 'azul'),
          st('jeans-para-dama-e1001051862', 'Jeans Jordache', 19.99, 'claro'),
          st('jeans-bota-recta-para-dama-e1001096572', 'Jeans Kalua', 26.99, 'crudo'),
          tienda('Stradivarius', 'https://www.stradivarius.com/pa/', 'Sección de jeans'),
        ],
      },
      {
        id: 'pantalon', nombre: 'Pantalón de vestir',
        colores: { negro: ['Negro', '#222126'], arena: ['Arena', '#c3b196'], marino: ['Azul marino', '#2b3650'] },
        tiendas: [
          st('pantalon-para-dama-e1001044790', 'Pantalón Only', 14.99, 'negro'),
          st('pantalon-para-dama-e1001156944', 'Pantalón Jacqueline de Yong', 24.99, 'arena'),
          st('pantalon-para-dama-e1001052452', 'Pantalón Vero Moda', 36.99, 'marino'),
        ],
      },
      {
        id: 'falda', nombre: 'Falda satinada midi', piernas: true,
        colores: { champan: ['Champán', '#d3b28c'], esmeralda: ['Esmeralda', '#1f5a48'], negra: ['Negra', '#222226'] },
        tiendas: [
          st('falda-contemporanea-para-dama-e1001022440', 'Falda Cyrus', 8.99, 'negra'),
          za('Faldas'),
          az('falda satinada midi mujer'),
        ],
      },
    ],
    zapatos: [
      {
        id: 'tenis', nombre: 'Tenis blancos', conShort: true,
        colores: { blanco: ['Blanco', '#f4f4f4'] },
        tiendas: [
          vn('30094265-tennis-old-skool-para-mujer-color-blanco', 'Old Skool', 53.19, 'blanco'),
          ad('zapatilla-samba-og-b75806', 'Samba OG', 119.95, 'blanco'),
        ],
      },
      {
        id: 'slingback', nombre: 'Destalonados de tacón bajo', conShort: true,
        colores: { negro: ['Negro', '#1d1d20'], nude: ['Nude', '#c39b80'] },
        tiendas: [
          st('zapatos-de-tacon-alto-para-dama-e1001145784', 'Zapatos Vizzano', 29.99, 'nude'),
          st('zapatos-de-tacon-bajo-para-dama-e1001148976', 'Destalonados Calza Flex', 24.99, 'gris'),
          za('Zapatos de mujer'),
        ],
      },
      {
        id: 'sandalia', nombre: 'Sandalias de tacón', conShort: true,
        colores: { dorada: ['Dorada', '#c9a24a'], plateada: ['Plateada', '#c2c5ca'] },
        tiendas: [
          st('sandalias-de-tacon-medio-para-dama-e1001064451', 'Sandalias Calza Flex', 17.49, 'plateada'),
          fx('ferrucci-sandalia-tacon-bloque-cuero-metalizado-gold', 'Sandalia Ferrucci de cuero', 119, 'dorada'),
          st('sandalias-de-tacon-alto-e1000863628', 'Sandalias Vizzano', 9, 'beige'),
        ],
      },
    ],
  },
};

// arriba / abajo / zapatos, como prenda-color
export const OCASIONES = [
  { id: 'diario', nombre: 'Universidad y diario', h: ['camiseta-blanca', 'jeans-azul', 'tenis-blanco'], m: ['camiseta-blanca', 'jeans-azul', 'tenis-blanco'],
    nota: 'Lo básico bien puesto: camiseta que te quede en los hombros y jeans que no arrastren.' },
  { id: 'oficina', nombre: 'Oficina', h: ['camisa-celeste', 'vestir-marino', 'mocasin-marron'], m: ['blusa-marfil', 'pantalon-negro', 'slingback-negro'],
    nota: 'Manga larga, porque el aire acondicionado de la oficina no perdona.' },
  { id: 'entrevista', nombre: 'Entrevista de trabajo', h: ['camisa-blanca', 'pantraje-carbon', 'oxford-negro'], m: ['blusa-marfil', 'pantalon-marino', 'slingback-nude'],
    nota: 'Dos colores y nada que distraiga. Plancha la noche antes.' },
  { id: 'viernes', nombre: 'Viernes casual', h: ['guayabera-blanca', 'vestir-marino', 'mocasin-marron'], m: ['blusa-vino', 'jeans-azul', 'slingback-negro'],
    nota: 'Una pieza formal y una relajada: guayabera con pantalón de vestir, o blusa satinada con jeans.' },
  { id: 'cena', nombre: 'Cena o cita', h: ['guayabera-blanca', 'lino-beige', 'alpargata-camel'], m: ['top-negro', 'falda-champan', 'sandalia-dorada'],
    nota: 'Telas claras o con un poco de brillo, que de noche se notan más.' },
  { id: 'fiesta', nombre: 'Fiesta', h: ['sobrecamisa-negra', 'jeannegro-negro', 'botin-negro'], m: ['top-negro', 'pantalon-negro', 'sandalia-plateada'],
    nota: 'Todo negro. El detalle lo ponen la cadena o las sandalias metálicas.' },
  { id: 'boda', nombre: 'Boda', h: ['traje-carbon', 'pantraje-carbon', 'oxford-negro'], m: ['blusa-esmeralda', 'falda-esmeralda', 'sandalia-dorada'],
    nota: 'Traje oscuro, o blusa y falda del mismo satén: parece un vestido y después se usan por separado.' },
  { id: 'brunch', nombre: 'Brunch', h: ['camiseta-negra', 'lino-beige', 'tenis-blanco'], m: ['camiseta-blanca', 'falda-champan', 'tenis-blanco'],
    nota: 'Una prenda elegante con tenis limpios.' },
  { id: 'finde', nombre: 'Fin de semana', h: ['palmeras-azul', 'jeans-claro', 'tenis-blanco'], m: ['top-blanco', 'jeans-claro', 'tenis-blanco'],
    nota: 'Jeans claros y tenis: sirve para el mall, el cine o la casa de un amigo.' },
  { id: 'almuerzo', nombre: 'Almuerzo frente al mar', h: ['guayabera-blanca', 'short-marino', 'alpargata-camel'], m: ['top-blanco', 'pantalon-arena', 'sandalia-dorada'],
    nota: 'Un punto más arreglado que la playa, pero igual de fresco.' },
  { id: 'calor', nombre: 'Noche de calor', h: ['palmeras-coral', 'jeannegro-negro', 'tenis-blanco'], m: ['top-blanco', 'falda-negra', 'sandalia-plateada'],
    nota: 'Arriba tela ligera, abajo negro.' },
  { id: 'playa', nombre: 'Playa', h: ['palmeras-verde', 'short-oliva', 'sandalia-marron'],
    nota: 'Camisa suelta, short sobre la rodilla y sandalias que aguanten la arena.' },
];

export const TIENDAS = [
  { t: "Steven's", u: 'https://stevens.com.pa/', donde: 'Albrook Mall, Multiplaza, Metromall, Altaplaza, Westland y Federal Mall en David', para: 'Casi todo el outfit en un solo lugar. Es donde salen los precios más bajos de esta página.', compra: 'Tienda y web' },
  { t: 'Felix', u: 'https://felix.com.pa/', donde: 'Vía España, Multiplaza, Albrook Mall, Town Center, Altaplaza y Metromall', para: 'Blusas, faldas y sandalias de vestir.', compra: 'Tienda y web' },
  { t: 'Tommy Hilfiger', u: 'https://pa.tommy.com/', para: 'Camisas Oxford, camisetas lisas y chinos.', compra: 'Web de Panamá' },
  { t: 'Vans', u: 'https://vans.com.pa/', para: 'Tenis y camisetas.', compra: 'Web de Panamá' },
  { t: 'adidas', u: 'https://www.adidas.pa/', para: 'Tenis blancos.', compra: 'Web de Panamá' },
  { t: 'Zara', u: 'https://www.zara.com/pa/', donde: 'Multiplaza y Albrook Mall', para: 'Lino, pantalones de vestir y faldas.', compra: 'Tienda y web' },
  { t: 'Stradivarius, Bershka y Pull&Bear', u: 'https://www.stradivarius.com/pa/', para: 'Jeans, tops y básicos de temporada.', compra: 'Web de Panamá' },
  { t: 'Massimo Dutti', u: 'https://www.massimodutti.com/pa/', para: 'Blusas y sastrería.', compra: 'Web de Panamá' },
  { t: 'Aldo', u: 'https://aldoshoes.com.pa/', para: 'Mocasines, botines y tacones.', compra: 'Web de Panamá' },
  { t: 'Amazon', u: 'https://www.amazon.com/', para: 'Lo que no aparezca aquí, como alpargatas de hombre. Suma el envío o tu casillero al precio.', compra: 'En línea' },
];
