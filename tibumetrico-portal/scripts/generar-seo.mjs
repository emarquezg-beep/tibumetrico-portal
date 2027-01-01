import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import sharp from 'sharp'
import { TODOS_LOS_ARTICULOS } from '../src/data/articulos.js'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const DIST_DIR = path.resolve(__dirname, '../dist')
const OG_DIR = path.join(DIST_DIR, 'og')
const SITE_URL = process.env.SITE_URL || 'https://tibumetrico.com'

fs.mkdirSync(OG_DIR, { recursive: true })
const baseHtml = fs.readFileSync(path.join(DIST_DIR, 'index.html'), 'utf-8')

function escaparHtml(str = '') {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/"/g, '&quot;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
}

function envolverLineas(texto, maxChars = 32, maxLineas = 4) {
  const palabras = String(texto || '').trim().split(/\s+/)
  const lineas = []
  let actual = ''
  for (const p of palabras) {
    const cand = actual ? `${actual} ${p}` : p
    if (cand.length <= maxChars) {
      actual = cand
    } else {
      if (actual) lineas.push(actual)
      actual = p
      if (lineas.length === maxLineas) break
    }
  }
  if (actual && lineas.length < maxLineas) lineas.push(actual)
  if (lineas.length === maxLineas && palabras.join(' ').length > lineas.join(' ').length) {
    lineas[maxLineas - 1] = lineas[maxLineas - 1].replace(/[.,;:]?$/, '…')
  }
  return lineas
}

async function generarTarjetaOg(archivoSalida, { categoria, titulo, subtitulo, cifra, subCifra, acento = 'navy' }) {
  const colorAcento = acento === 'terracotta' ? '#B84A39' : '#1E3A5F'
  const lineasTitulo = envolverLineas(titulo, cifra ? 30 : 42, 4)
  const lineasSub = envolverLineas(subtitulo, cifra ? 46 : 68, 2)

  const tspansTitulo = lineasTitulo
    .map((l, i) => `<tspan x="64" dy="${i === 0 ? 0 : 54}">${escaparHtml(l)}</tspan>`)
    .join('')

  const ySub = 225 + lineasTitulo.length * 54 + 18
  const tspansSub = lineasSub
    .map((l, i) => `<tspan x="64" dy="${i === 0 ? 0 : 32}">${escaparHtml(l)}</tspan>`)
    .join('')

  const bloqueMetrica = cifra
    ? `
      <rect x="810" y="150" width="326" height="360" fill="#FFFFFF" stroke="#D4D4D8" stroke-width="2" />
      <rect x="810" y="150" width="326" height="8" fill="${colorAcento}" />
      <text x="842" y="215" font-family="monospace, sans-serif" font-size="16" font-weight="700" letter-spacing="2" fill="#71717A">DATO ANCLA</text>
      <text x="842" y="315" font-family="monospace, sans-serif" font-size="48" font-weight="800" fill="${colorAcento}">${escaparHtml(cifra)}</text>
      <line x1="842" y1="350" x2="1104" y2="350" stroke="#E4E4E7" stroke-width="2" />
      <text x="842" y="395" font-family="sans-serif" font-size="20" font-weight="600" fill="#3F3F46">
        ${envolverLineas(subCifra || '', 24, 3)
          .map((l, i) => `<tspan x="842" dy="${i === 0 ? 0 : 28}">${escaparHtml(l)}</tspan>`)
          .join('')}
      </text>
    `
    : ''

  const svg = `
  <svg width="1200" height="630" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
    <rect width="1200" height="630" fill="#F4F4F2" />
    <rect x="0" y="0" width="1200" height="12" fill="#161616" />

    <!-- Marca superior -->
    <g transform="translate(64, 54)">
      <polygon points="22,2 42,22 22,42 2,22" fill="none" stroke="#161616" stroke-width="3.5" />
      <circle cx="22" cy="22" r="4.5" fill="#B84A39" />
      <text x="58" y="29" font-family="sans-serif" font-size="24" font-weight="900" letter-spacing="2" fill="#161616">TIBUMÉTRICO</text>
    </g>

    <rect x="64" y="128" width="12" height="12" fill="${colorAcento}" />
    <text x="88" y="140" font-family="monospace, sans-serif" font-size="18" font-weight="700" letter-spacing="2" fill="${colorAcento}">
      ${escaparHtml((categoria || 'ANÁLISIS · LVBP').toUpperCase())}
    </text>

    <!-- Titular -->
    <text x="64" y="215" font-family="sans-serif" font-size="44" font-weight="900" fill="#161616">
      ${tspansTitulo}
    </text>

    <!-- Bajada -->
    <text x="64" y="${ySub}" font-family="sans-serif" font-size="22" font-weight="400" fill="#52525B">
      ${tspansSub}
    </text>

    ${bloqueMetrica}

    <!-- Pie editorial -->
    <line x1="64" y1="548" x2="1136" y2="548" stroke="#D4D4D8" stroke-width="2" />
    <text x="64" y="585" font-family="monospace, sans-serif" font-size="18" font-weight="700" fill="#52525B">
      El estándar sabermétrico de la LVBP y el Caribe
    </text>
    <text x="1136" y="585" text-anchor="end" font-family="monospace, sans-serif" font-size="18" font-weight="700" fill="#161616">
      tibumetrico.com
    </text>
  </svg>`

  await sharp(Buffer.from(svg)).png({ compressionLevel: 9 }).toFile(archivoSalida)
}

function upsertMeta(html, attrName, attrVal, contentVal) {
  const esc = escaparHtml(contentVal)
  const regex = new RegExp(`<meta\\s+${attrName}="${attrVal}"\\s+content="[^"]*"\\s*/?>`, 'i')
  const tag = `<meta ${attrName}="${attrVal}" content="${esc}" />`
  if (regex.test(html)) {
    return html.replace(regex, tag)
  }
  return html.replace('</head>', `  ${tag}\n  </head>`)
}

function inyectarSeoEnHtml(html, { title, description, canonical, imageUrl, type = 'website', jsonLd = null }) {
  let out = html
    .replace(/<title>.*?<\/title>/s, `<title>${escaparHtml(title)}</title>`)
    .replace(
      /<link\s+rel="canonical"\s+href="[^"]*"\s*\/?>/s,
      `<link rel="canonical" href="${escaparHtml(canonical)}" />`
    )

  out = upsertMeta(out, 'name', 'description', description)
  out = upsertMeta(out, 'property', 'og:type', type)
  out = upsertMeta(out, 'property', 'og:site_name', 'TIBUMÉTRICO')
  out = upsertMeta(out, 'property', 'og:title', title)
  out = upsertMeta(out, 'property', 'og:description', description)
  out = upsertMeta(out, 'property', 'og:url', canonical)
  out = upsertMeta(out, 'property', 'og:image', imageUrl)
  out = upsertMeta(out, 'property', 'og:image:width', '1200')
  out = upsertMeta(out, 'property', 'og:image:height', '630')

  out = upsertMeta(out, 'name', 'twitter:card', 'summary_large_image')
  out = upsertMeta(out, 'name', 'twitter:title', title)
  out = upsertMeta(out, 'name', 'twitter:description', description)
  out = upsertMeta(out, 'name', 'twitter:image', imageUrl)

  if (jsonLd) {
    const ldScript = `  <script type="application/ld+json">${JSON.stringify(jsonLd)}</script>\n  </head>`
    out = out.replace('</head>', ldScript)
  }
  return out
}

function escribirPagina(rutaRelativa, meta) {
  const dirDestino = path.join(DIST_DIR, rutaRelativa)
  fs.mkdirSync(dirDestino, { recursive: true })
  fs.writeFileSync(path.join(dirDestino, 'index.html'), inyectarSeoEnHtml(baseHtml, meta), 'utf-8')
}

// 0. Tarjeta OG por defecto (portada y secciones)
const defaultOgUrl = `${SITE_URL}/og/default.png`
await generarTarjetaOg(path.join(OG_DIR, 'default.png'), {
  categoria: 'PLATAFORMA SABERMÉTRICA · LVBP & CARIBE',
  titulo: 'El estándar sabermétrico de la LVBP y el Caribe',
  subtitulo: 'Power Ranking interliga, WPA en vivo, WAR histórico (2015–2026) y seguimiento organizacional 365 días.',
  acento: 'navy',
})

// Actualizar tambien dist/index.html (portada) con la imagen OG
fs.writeFileSync(
  path.join(DIST_DIR, 'index.html'),
  inyectarSeoEnHtml(baseHtml, {
    title: 'TIBUMÉTRICO · El estándar sabermétrico de la LVBP y el Caribe',
    description:
      'Análisis sabermétrico avanzado de la LVBP y el Caribe: Power Ranking 0-100, WPA en vivo, WAR histórico (2015-2026) y seguimiento de organizaciones 365 días.',
    canonical: `${SITE_URL}/`,
    imageUrl: defaultOgUrl,
  }),
  'utf-8'
)

// 1. Paginas principales (/lvbp, /caribe, /historico, /organizaciones)
escribirPagina('lvbp', {
  title: 'Power Ranking LVBP, WPA 2026 & Importados · TIBUMÉTRICO',
  description:
    'Tabla sabermétrica completa de la LVBP: Power Ranking 0-100, WPA acumulado, WPA/LI, filtro de importados y expedientes multi-liga.',
  canonical: `${SITE_URL}/lvbp`,
  imageUrl: defaultOgUrl,
})

escribirPagina('caribe', {
  title: 'Power Ranking Serie del Caribe (4 Ligas) & Simulador · TIBUMÉTRICO',
  description:
    'Ranking unificado de las 32 franquicias de LVBP, LIDOM, LMP y LBPRC bajo una misma escala y simulador de duelos interligas.',
  canonical: `${SITE_URL}/caribe`,
  imageUrl: defaultOgUrl,
})

escribirPagina('historico', {
  title: 'Ranking Histórico WAR-LVBP (2015–2026) & RE24 · TIBUMÉTRICO',
  description: 'Líderes históricos acumulados de oWAR, fWAR y RE24 en la era play-by-play de la LVBP (2015–2026).',
  canonical: `${SITE_URL}/historico`,
  imageUrl: defaultOgUrl,
})

escribirPagina('organizaciones', {
  title: 'Organizaciones LVBP 365 Días · Reservas, MLB, MiLB y LMBP · TIBUMÉTRICO',
  description:
    'Seguimiento completo de las 8 franquicias de la LVBP los 365 días del año: reservas criollas, actividad en MLB, Ligas Menores y Liga Mayor (LMBP).',
  canonical: `${SITE_URL}/organizaciones`,
  imageUrl: defaultOgUrl,
})

escribirPagina('sistema', {
  title: 'Blueprint técnico: Pipeline de béisbol con Python y DuckDB · TIBUMÉTRICO',
  description:
    'La arquitectura real que usamos en Tibumétrico para procesar, validar y despachar reportes automáticos. Descarga el PDF técnico de 5 páginas.',
  canonical: `${SITE_URL}/sistema`,
  imageUrl: defaultOgUrl,
})

// 2. Una pagina pre-renderizada y una tarjeta PNG por cada articulo (/articulo/<slug>)
const urlsSitemap = [
  { loc: `${SITE_URL}/`, priority: '1.0', changefreq: 'daily' },
  { loc: `${SITE_URL}/lvbp`, priority: '0.9', changefreq: 'daily' },
  { loc: `${SITE_URL}/caribe`, priority: '0.9', changefreq: 'daily' },
  { loc: `${SITE_URL}/historico`, priority: '0.85', changefreq: 'daily' },
  { loc: `${SITE_URL}/organizaciones`, priority: '0.85', changefreq: 'daily' },
  { loc: `${SITE_URL}/sistema`, priority: '0.8', changefreq: 'monthly' },
]

for (const art of TODOS_LOS_ARTICULOS) {
  const canonical = `${SITE_URL}/articulo/${art.slug}`
  const imageUrl = `${SITE_URL}/og/${art.slug}.png`
  const description = art.seoDescription || art.bajada

  await generarTarjetaOg(path.join(OG_DIR, `${art.slug}.png`), {
    categoria: art.categoria,
    titulo: art.titulo,
    subtitulo: art.bajada,
    cifra: art.metricaArte?.valor || art.datoDestacado?.cifra || '',
    subCifra: art.metricaArte?.sub || art.datoDestacado?.etiqueta || '',
    acento: art.metricaArte?.acento || 'navy',
  })

  const jsonLd = {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: art.titulo,
    description,
    image: [imageUrl],
    datePublished: art.fechaISO || '2026-11-26',
    author: {
      '@type': 'Person',
      name: art.autor,
    },
    publisher: {
      '@type': 'Organization',
      name: 'TIBUMÉTRICO',
    },
    mainEntityOfPage: canonical,
    keywords: art.keywords || '',
  }

  escribirPagina(path.join('articulo', art.slug), {
    title: `${art.titulo} · TIBUMÉTRICO`,
    description,
    canonical,
    imageUrl,
    type: 'article',
    jsonLd,
  })

  urlsSitemap.push({
    loc: canonical,
    lastmod: art.fechaISO || '2026-11-26',
    priority: '0.85',
    changefreq: 'weekly',
  })
}

// 3. Generar sitemap.xml y robots.txt
const sitemapXml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urlsSitemap
  .map(
    (u) => `  <url>
    <loc>${u.loc}</loc>${u.lastmod ? `\n    <lastmod>${u.lastmod}</lastmod>` : ''}
    <changefreq>${u.changefreq}</changefreq>
    <priority>${u.priority}</priority>
  </url>`
  )
  .join('\n')}
</urlset>
`
fs.writeFileSync(path.join(DIST_DIR, 'sitemap.xml'), sitemapXml, 'utf-8')

const robotsTxt = `User-agent: *
Allow: /

Sitemap: ${SITE_URL}/sitemap.xml
`
fs.writeFileSync(path.join(DIST_DIR, 'robots.txt'), robotsTxt, 'utf-8')

console.log(`[SEO] Generadas ${TODOS_LOS_ARTICULOS.length} paginas + tarjetas OG PNG + sitemap.xml y robots.txt`)

// Ruta estatica /publicar (oculta para buscadores)
fs.mkdirSync('dist/publicar', { recursive: true })
const htmlPub = fs
  .readFileSync('dist/index.html', 'utf-8')
  .replace('content="index, follow"', 'content="noindex, nofollow"')
fs.writeFileSync('dist/publicar/index.html', htmlPub, 'utf-8')
console.log('[SEO] Ruta /publicar generada (noindex)')