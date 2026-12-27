# UniAtlas Global

Atlas de instituciones de educación superior con mapa interactivo y agrupación de ubicaciones reales, búsqueda, directorio, ranking científico por publicación e impacto, filtros por país/continente, favoritos, comparación y exportación CSV. Interfaz en español, sin backend ni APIs de pago.

## Publicación en GitHub Pages (sin servidor)

1. Crea un repositorio público, por ejemplo `UniAtlas-Global`, en GitHub.
2. Sube todo el contenido de este ZIP a la raíz de la rama principal (`main`). El archivo `index.html` debe estar en la raíz.
3. Settings → Pages → Build and deployment → Deploy from a branch → main / (root) → Save.
4. GitHub mostrará el enlace publicado. También puede desplegarse en un alojamiento estático compatible.

Para probar localmente, abre una terminal en la carpeta descomprimida y ejecuta `python -m http.server 8000`; abre http://localhost:8000. No abras directamente index.html con file:// porque el navegador necesita servir los JSON mediante HTTP.

## Alcance y metodología
- Hipo University Domains List (MIT) y Wikidata (CC0), integrados por coincidencia conservadora de nombre o dominio y país. No es un censo completo ni valida automáticamente enlaces o acreditaciones.
- CWTS Leiden Ranking Open Edition 2026 (CC0): 2.963 instituciones con datos numéricos publicados, período 2021–2024, todas las áreas, publicaciones núcleo, conteo fraccionado, mínimo de 100 publicaciones; P, P(top 1%) y PP(top 1%). Un registro sin valores numéricos se omitió. Los empates en la métrica comparten posición. Se vinculan al directorio por nombre normalizado y país; también se incorporan cinco equivalencias español-inglés verificadas por nombre para Colombia. No equivale a ranking de calidad docente.
- Mapas Natural Earth / world-atlas; metadatos mledoze/countries. Datos importados 27/12/2026.
- La base de datos está incluida. No se necesita una cuenta para buscar. Favoritos y comparaciones se almacenan localmente.

Fuentes originales:
- https://github.com/Hipo/university-domains-list
- https://query.wikidata.org/
- https://open.leidenranking.com/resources
- https://open.leidenranking.com/ranking/2026/list
- https://github.com/mledoze/countries
- https://github.com/topojson/world-atlas

La aplicación es estática. Para actualizar las bases es necesario regenerar los JSON o sustituirlos con archivos compatibles y volver a publicar. La copia incluye el script de actualización Hipo y auditoría de enlaces. Los datos históricos de otras fuentes se distribuyen como JSON procesado. Las fuentes de datos pueden variar y no están verificadas enlace por enlace.

## Versión 2 · información académica ampliada

- Cinco disciplinas reales de CWTS Leiden Open Edition 2026 (2021–2024).
- Clasificación público/privado para 5.017 registros, basada en clases explícitas Wikidata, SNIES y College Scorecard.
- 103 fichas SNIES enlazadas (registro histórico, verificar vigencia) y 2.086 fichas College Scorecard de EE. UU. Edición institucional 2026-11-02.
- 129.004 campos de estudio/credenciales con titulaciones históricas de College Scorecard (edición 2026-10-15), vinculados por institución. No garantizan oferta actual ni modalidad de cada programa.
- Costos publicados en USD, indicadores de admisión, acreditación registrada, resultados laborales de cohortes, y calculadora de presupuesto personal. El indicador laboral no es una tasa mundial de empleabilidad.
- Catálogos oficiales de becas, admisión, programas y movilidad. No se asegura que convocatorias estén abiertas.
- El registro de fuentes está en dist/resources.json (o resources.json en la copia plana).
- No se añaden datos ficticios donde falta información.

### Publicar y mantener actualizado con GitHub Actions (recomendado)
Esta copia tiene el workflow `.github/workflows/uniatlas.yml`. No subas el ZIP cerrado: extrae **todos** los archivos, incluido el directorio oculto `.github`. Si usas GitHub Desktop o Git no se omiten carpetas ocultas.
1. Crea un repositorio **público** llamado `UniAtlas-Global` en GitHub.
2. Sube los archivos extraídos a la rama `main` (incluido `index.html` y todas las bases JSON estáticas).
3. En Settings → Pages, elige **GitHub Actions** como Source.
4. En Actions selecciona “UniAtlas - publicación y actualización semanal”, y ejecuta “Run workflow” si no se ha iniciado automáticamente.
5. El enlace público de Pages se muestra en Settings → Pages tras la publicación.
6. El flujo corre cada lunes (11:20 UTC, 06:20 Colombia), o manualmente; añade registros Hipo no duplicados, actualiza dominios de registros exclusivos de Hipo con coincidencia exacta única, revisa 120 enlaces rotativos mediante HTTP HEAD, registra el resultado y publica. Los errores de conexión no eliminan registros ni prueban baja. GitHub puede suspender flujos programados de repos públicos sin actividad; verifica la pestaña Actions. Los rankings, archivos de Scorecard y SNIES requieren importaciones independientes.

Requiere GitHub Actions habilitado y permisos de escritura para el workflow; sin GitHub no hay ejecución semanal. Si eliges la publicación simple desde main/root, el contenido funciona, pero para actualización y publicación automática usa GitHub Actions. No contiene claves ni tokens privados.

Fuente de datos adicional: https://collegescorecard.ed.gov/data/ ; https://www.datos.gov.co/resource/n5yy-8nav.json ; https://open.leidenranking.com/information/fields.
