# Documentación Técnica · Tibumétrico (LVBP & Caribe)

## 1. Arquitectura de Datos y Pipelines
El ecosistema opera en cuatro módulos conectados a una caché compartida (`raw/carrera_jugadores/`) y exporta cuatro archivos estáticos optimizados para el frontend en Vercel (`public/data/`)[cite: 5]:

| Componente | Ubicación | Función Principal |
| :--- | :--- | :--- |
| `sincronizar_portal_jugadores.py` | `lvbp/tibumetrico_mlb_puro/` | Sincroniza rosters activos/anunciados LVBP, calcula métricas PBP, integra WPA oficial, clasifica importados y genera `portal_jugadores.json`[cite: 5]. |
| `construir_caribe.py` | `lvbp/tibumetrico_caribe/` | Descarga calendarios y boxscores de LVBP, LIDOM, LMP y LBPRC, normaliza talento multi-liga y genera `portal_caribe.json`[cite: 5]. |
| `exportar_historico_war.py` | `lvbp/tibumetrico_mlb_puro/` | Acumula las 12 temporadas play-by-play (`2015–2026`) desde `owar_lvbp_2015_2026.csv` y `fwar_lvbp_2015_2026.csv` y genera `portal_historico.json`. |
| `gestionar_reservas.py` + `exportar_organizaciones.py` | `lvbp/tibumetrico_mlb_puro/` | Mantiene el maestro de **1,092 peloteros criollos** (`maestro_reservas_lvbp.json` + `cambios_lvbp_oficiales.json`), detecta actividad 365 días (`LVBP`, `MLB`, `MiLB`, `LMBP`) y genera `portal_organizaciones.json`. |
| `wpa_temporada.py` | `lvbp/tibumetrico_mlb_puro/` | Calcula WPA, WPA/LI y pLI por jugador a partir de estados de juego y genera `wpa_temporada_{season}.csv`[cite: 5]. |
| `raw/carrera_jugadores/{id}.json` | `lvbp/tibumetrico_mlb_puro/` | Caché local de historiales `yearByYear` (MLB + Ligas Menores)[cite: 5]. |
| `raw/biografia_jugadores.json` | `lvbp/tibumetrico_mlb_puro/` | Caché local de país de nacimiento (`birthCountry`) y posición primaria consultados en lotes[cite: 5]. |
---

## 2. Reglas de Extracción y Calibración (MLB Stats API)

### A. Historial Multi-Liga (MLB + MiLB)
* **Endpoint:** `https://statsapi.mlb.com/api/v1/people/{pid}/stats?stats=yearByYear&gameType=R&group=hitting,pitching&leagueListId=mlb_milb`[cite: 7]
* **Motivo técnico:** El parámetro `leagueListId=mlb_milb` fuerza a la API a devolver todas las categorías de Ligas Menores (Triple-A, Doble-A, Clase A+, Clase A, Rookie) junto con Grandes Ligas, evitando el sesgo de muestra pequeña en prospectos que aún no han debutado en MLB[cite: 7].
* **Saneamiento numérico (`_safe_float`):** Convierte cadenas especiales de la API como `-.--` (efectividad/WHIP con `0.0 IP`) o `.---` a valores seguros sin interrumpir el pipeline[cite: 7].

### B. Enriquecimiento Oficial de Pitcheo LVBP (CL, ERA, G-P, SV)
* **Función:** `cargar_pitcheo_oficial_lvbp_api(seasons)`[cite: 7]
* **Endpoint:** `https://statsapi.mlb.com/api/v1/stats?stats=season&group=pitching&sportId=17&leagueId=135&season={sea}&playerPool=ALL&limit=1000`[cite: 7]
* **Funcionamiento:** Realiza 1 petición HTTP por temporada para obtener victorias (W), derrotas (L), salvados (SV), carreras limpias (ER / CL) y efectividad (ERA) oficiales, inyectándolos sobre las filas generadas desde `plate_appearances` (que aportan IP, H, HR, BB, SO, WHIP, FIP y K-BB%)[cite: 7].

---

## 3. Integración de WPA y Métricas de Impacto Real
La función `cargar_wpa_temporada(season)` ejecuta `wpa_temporada.py` en segundo plano y lee el archivo `wpa_temporada_{season}.csv` más reciente bajo el siguiente mapeo de columnas[cite: 7]:

| Campo en `portal_jugadores.json` | Columna en `wpa_temporada_2026.csv` | Descripción |
| :--- | :--- | :--- |
| `wpa` | `wpa_total` | Probabilidad de victoria añadida acumulada (bateo + pitcheo)[cite: 7]. |
| `wpa_li` | `wpa_li_total` | WPA neutralizado por contexto de apremio (*Leverage Index*)[cite: 7]. |
| `pli` | `pli_total` | Índice de apremio promedio de las apariciones del jugador (`1.00` = neutral)[cite: 7]. |

---

## 4. Clasificación Automática de Importados (`es_importado`)
La detección de refuerzos extranjeros funciona de manera uniforme para las 4 ligas invernales mediante `obtener_biografia_lote(player_ids)` (consultas en bloques de 100 IDs a `/api/v1/people?personIds=...`)[cite: 7]:

* **LVBP (`leagueId=135`):** Se marca `es_importado = True` si `birthCountry` es distinto de `"Venezuela"`/`"VEN"`, o si existe en `tibumetrico_importados.duckdb` (`importados_actuales`) / `importados_temporada.json` con país distinto de `"VEN"`/`"Venezuela"`[cite: 7].
* **LIDOM (`leagueId=131`):** `birthCountry != "Dominican Republic"`[cite: 7].
* **LMP (`leagueId=132`):** `birthCountry != "Mexico"`[cite: 7].
* **LBPRC (`leagueId=133`):** `birthCountry != "Puerto Rico"` (distingue jugadores nacidos en EE. UU. continental como importados)[cite: 7].

---

## 5. Arquitectura Frontend, CMS Git-Ops y SEO (`tibumetrico-portal`)

### Identidad Visual y Dominio
* **Dominio y Branding:** Desplegado en `https://tibumetrico.com` con el lema *"El estándar sabermétrico de la LVBP y el Caribe"* e identidad vectorial propia del diamante en `public/favicon.svg`[cite: 5].
* **Sistema Editorial:** Diseño editorial suizo de alta legibilidad con fondo Blanco Piedra (`#F4F4F2`), superficies de tablas en Blanco Puro (`#FFFFFF`), bloques de contraste en Carbón (`#161616`), acento institucional en Azul Marino (`#1E3A5F`), acento organizacional en Verde Bosque (`#2E5A44`) y acento de élite/alertas en Terracota (`#B84A39`)[cite: 5].
* **Tipografía:** `Inter` para lectura editorial y encabezados; `JetBrains Mono` para alineación tabular exacta en estadísticas[cite: 5].

### Capa Editorial y Sistema de Publicación Git-Ops (`/publicar`)
El portal opera sin base de datos externa mediante un flujo Git-Ops automatizado[cite: 5]:
* **`src/data/editorial.json`:** Fuente única de verdad del contenido editorial, estructurada en 4 secciones: `fijados` (3 pilares metodológicos: `#01 Power Ranking`, `#02 WPA`, `#03 oWAR/fWAR`), `principal` (artículo hero), `destacados` (investigaciones) y `notas` (apuntes breves)[cite: 5].
* **`src/data/articulos.js`:** Importa `editorial.json` (`with { type: 'json' }`) y expone los arreglos y helpers de enrutamiento (`TODOS_LOS_ARTICULOS`, `buscarArticuloPorSlug`)[cite: 5].
* **`src/components/PublicarView.vue` (`/publicar`):** Editor visual protegido por contraseña con vista previa en vivo, generación automática de `slug`, tiempo de lectura y metadatos SEO, soporte de sintaxis ligera (`##` para subtítulos, `>` para citas) e importador directo **`{ } Pegar JSON del Skill`** compatible con el Skill de Gemini `redactor-blog-tibumetrico`[cite: 5].
* **`api/publicar.js`:** Función Serverless en Vercel que valida `EDITOR_PASSWORD`, lee `src/data/editorial.json` mediante la API de GitHub (`GITHUB_TOKEN`, `GITHUB_OWNER`, `GITHUB_REPO`), inserta el nuevo artículo (promoviendo el principal anterior a destacados si corresponde) y realiza el commit automático a `main` para disparar el redespliegue[cite: 5].

### Pre-renderizado SEO y Enrutamiento (`scripts/generar-seo.mjs` y `vercel.json`)
* **Build Pipeline (`npm run build`):** Ejecuta `vite build && node scripts/generar-seo.mjs`. El script post-build genera archivos HTML estáticos pre-renderizados con etiquetas `<title>`, `meta description`, `canonical`, Open Graph, Twitter Cards y datos estructurados JSON-LD para `/`, `/lvbp`, `/caribe`, `/historico`, `/organizaciones` y cada `/articulo/:slug`, además de regenerar `dist/sitemap.xml` y crear `dist/publicar/index.html` con `noindex, nofollow`[cite: 5].
* **`vercel.json`:** Configura `cleanUrls: true` y enruta `/articulo/:slug`, `/lvbp`, `/caribe`, `/historico`, `/organizaciones` y `/publicar` hacia sus respectivos `index.html` estáticos (con respaldo SPA `/(.*) -> /index.html`)[cite: 5].

### Vistas Principales (`src/App.vue`)
* **Vista Editorial (`/`):** Hero con artículo principal + tarjeta en vivo del Top 5 del Caribe, franja de las **3 Guías Metodológicas Fijadas**, retícula asimétrica de notas breves e investigaciones, franja oscura con las 6 mejores franquicias y lector de artículos con URLs limpias (`/articulo/:slug`)[cite: 5].
* **Vista LVBP (`/lvbp`):** Power Ranking de los 8 equipos, ordenamiento dual (`Power 0–100`, `WPA 2026`, `WPA/LI`) ascendente/descendente, filtro de origen (`Todos` / `Importados` / `Criollos`) y expedientes expandibles con totales por liga y de carrera (`calcularTotalesBateo` y `calcularTotalesPitcheo`)[cite: 5].
* **Vista Caribe · 4 Ligas (`/caribe`):** Simulador interligas en terreno neutral (`PF 1.00` con modelo logístico + Poisson `xR`), ranking unificado de las 32 franquicias y tabla global filtrable por liga, rol e importados[cite: 5].
* **Vista Histórico (`/historico`):** Líderes acumulados de `WAR Total`, `oWAR`, `fWAR` y `RE24` de la era play-by-play LVBP (`2015–2026`, 2,030 peloteros), filtrable por franquicia y rol con desglose temporada por temporada.
* **Vista Organizaciones (`/organizaciones`):** Seguimiento 365 días de las 8 franquicias LVBP (`1,092` peloteros criollos en reserva), tarjetas comparativas por `Top 15`, filtros por actividad actual (`LVBP`, `MLB`, `MiLB`, `LMBP`, `Sin juego 2026`) y expediente multi-liga completo.

---

## 6. Rutina de Actualización Diaria (Comandos de Despliegue)
Para actualizar los datos estadísticos tras cada jornada y publicarlos en producción (ejecutado automáticamente cada madrugada por `run_diario.bat`)[cite: 5]:

```powershell
# 1. Actualizar LVBP, Histórico WAR (2015-2026) y Organizaciones 365 días
cd C:\Users\emarq\Documents\Proyectos\lvbp\tibumetrico_mlb_puro
python sincronizar_portal_jugadores.py
python exportar_historico_war.py
python exportar_organizaciones.py

# 2. Actualizar Caribe (LVBP, LIDOM, LMP, LBPRC)
cd C:\Users\emarq\Documents\Proyectos\lvbp\tibumetrico_caribe
python construir_caribe.py

# 3. Copiar los 4 JSON al repositorio web y desplegar en Vercel
copy -Force C:\Users\emarq\Documents\Proyectos\lvbp\tibumetrico_mlb_puro\portal_jugadores.json C:\Users\emarq\Documents\Proyectos\tibumetrico-portal\public\data\portal_jugadores.json
copy -Force C:\Users\emarq\Documents\Proyectos\lvbp\tibumetrico_mlb_puro\portal_historico.json C:\Users\emarq\Documents\Proyectos\tibumetrico-portal\public\data\portal_historico.json
copy -Force C:\Users\emarq\Documents\Proyectos\lvbp\tibumetrico_mlb_puro\portal_organizaciones.json C:\Users\emarq\Documents\Proyectos\tibumetrico-portal\public\data\portal_organizaciones.json
copy -Force C:\Users\emarq\Documents\Proyectos\lvbp\tibumetrico_caribe\portal_caribe.json C:\Users\emarq\Documents\Proyectos\tibumetrico-portal\public\data\portal_caribe.json

cd C:\Users\emarq\Documents\Proyectos\tibumetrico-portal
git add public/data/
git commit -m "Actualizacion diaria de datos LVBP, Caribe, Historico y Organizaciones"
git push origin main