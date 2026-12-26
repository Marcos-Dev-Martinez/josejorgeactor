# Web de Jose Jorge, actor

Web profesional de Jose Jorge, actor de drama y comedia y reportero de calle de Bugueados. Es una sola página con dos modos, Drama y Comedia, que se cambian con el botón de arriba. Está en español y en inglés (`/en/`).

**Dirección:** https://josejorgeactor.com. Para mandar a una marca directamente al modo comedia: https://josejorgeactor.com/?modo=comedia

## Tecnologías

- HTML5 semántico, CSS3 y JavaScript sin frameworks, generados con Python (Jinja2 y Pillow) a partir de un único archivo de datos
- GitHub Pages: publica la carpeta `docs/` en cuanto cambia
- GitHub Actions para la actualización diaria

## Qué tiene de particular

- **Se mantiene viva sola.** Cada día GitHub mira el canal de YouTube de Bugueados. Si hay un vídeo nuevo, lo añade con su título, fecha, duración y un fotograma, y la web se publica sola. Los shorts no entran. Las cifras (proyectos, premios, vídeos) se cuentan solas a partir de los datos, y la etiqueta «Nuevo» desaparece sola a las pocas semanas.
- **Dos modos en una página.** Drama, en negro y dorado, para directores de casting. Comedia, en negro y amarillo, para marcas y productoras de humor.
- **Pensada para Google y para los buscadores con IA.** Cada vídeo lleva sus datos estructurados y está en el `sitemap.xml`. Hay ficha de persona con premios, preguntas frecuentes marcadas y un `llms.txt` con todo el perfil en texto.
- **Rápida.** Imágenes en AVIF con JPG de reserva, a varios tamaños, y tipografías autoalojadas. Lighthouse: rendimiento 96–99, y 100 en accesibilidad, buenas prácticas y SEO.
- **Los vídeos no cargan nada de YouTube hasta que alguien pulsa play.** Se abren en una ventana con `youtube-nocookie.com`.
- **Contratar es fácil.** Contacto de la representante, formulario de self-tape que prepara el correo, WhatsApp para marcas, y kit de casting descargable con fotos en alta y CV en PDF en los dos idiomas.

## Estructura

```
docs/                Todo lo que se publica. Lo genera build.py: no se edita a mano
data/site.json       TODO el contenido: vídeos, episodios, fotos, trayectoria, premios, contacto, dirección de la web
templates/           La página (page.html.j2), estilos (site.css), código (site.js), CV y vista previa al compartir
templates/legal/     Textos del aviso legal y de privacidad y cookies, en español e inglés
build.py             Monta la web en docs/. Los textos fijos de la interfaz están aquí (TEXTOS)
src/photos/          Fotos del book, originales
src/posters/         Fotogramas de los vídeos, con el ID de YouTube como nombre
src/brand/           Logo y sello de Bugueados
assets/fonts/        Tipografías (woff2)
static/              CV en PDF, imágenes para compartir y favicons ya hechos
tools/images.py      Optimiza las fotos (solo las que han cambiado)
tools/sync_youtube.py  Busca vídeos nuevos en el canal de Bugueados
.github/workflows/   La actualización diaria
```

## Cómo se edita

Lo normal es pedírselo a Claude: se le pasa el enlace de YouTube o las fotos, deja los archivos cambiados en esta carpeta y los sube con GitHub Desktop. GitHub Pages publica el cambio en un minuto.

**Antes de tocar nada, en GitHub Desktop, «Fetch origin» y luego «Pull».** GitHub guarda aquí los vídeos nuevos de Bugueados cada vez que aparecen, así que la copia del ordenador se queda atrás.

**Una escena o un vídeo nuevo** (que no sea de Bugueados): se añade una entrada en `videos` dentro de `data/site.json`:

```json
{"yt": "ID_DE_YOUTUBE", "cat": "drama", "slot": "row", "dur": 75, "date": "2026-12-20",
 "poster": "yt", "title": {"es": "Título", "en": "Title"},
 "meta": {"es": "Drama · escena completa", "en": "Drama · full scene"},
 "badge": {"es": "Escena completa", "en": "Full scene"}}
```

- `cat` es `drama` o `comedia`.
- `slot` es `main` (el grande), `side` (los dos de la derecha) o `row` (la fila de abajo).
- Con `"poster": "yt"` usa `src/posters/ID_DE_YOUTUBE.jpg`, que tiene que ser un fotograma del vídeo. Con `"photo:largo-2"` usa una foto del book.
- Las escenas de la agencia están **ocultas** en YouTube, y los vídeos ocultos no salen en el canal, así que estas no entran solas.

**Una foto nueva:** el JPG va en `src/photos/` y se añade a `photos` en `data/site.json` con su texto alternativo en los dos idiomas. Entra sola en el book y en el kit de casting. Con `"solo_kit": true` va en el kit pero no se ve en la web. Con `"recorte": [x0, y0, x1, y1]` (de 0 a 1) se elige el encuadre de la cuadrícula; el visor y la descarga dan la foto entera.

**Quitar un episodio de Bugueados:** se añade su ID a la lista `ignorar` dentro de `bugueados`.

## El dominio

`josejorgeactor.com` está en DonDominio, a nombre de María Carmen, y se renueva solo cada diciembre. Apunta a GitHub Pages con estos registros en su zona DNS:

| Nombre | Tipo | Valor |
|---|---|---|
| `josejorgeactor.com` | ANAME | `marcos-dev-martinez.github.io` |
| `www.josejorgeactor.com` | CNAME | `marcos-dev-martinez.github.io` |
| `josejorgeactor.com` | TXT | `google-site-verification=…`. Verifica la web en Google Search Console: no borrarlo |
| `_github-pages-challenge-marcos-dev-martinez.josejorgeactor.com` | TXT | El código que da GitHub. Verifica el dominio para que nadie más pueda usarlo en GitHub Pages: no borrarlo |

La dirección con `www` y la de `github.io` redirigen solas al dominio. El archivo `docs/CNAME` le dice a GitHub qué dominio usar: lo crea `build.py` a partir de `site_url`, en `data/site.json`.

## Aviso legal y privacidad

Los datos del titular son los mismos que en mariacarmensanchez.com y están en `legal`, dentro de `data/site.json`. El NIF sale en esas páginas solo si se escribe en `data/nif.txt`; con el archivo vacío no aparece. Si se añade a la web algo que recoja datos o use cookies (estadísticas, por ejemplo), hay que cambiar también `templates/legal/privacidad-es.html` y `privacidad-en.html`.

## La actualización diaria

`.github/workflows/actualizar.yml` se ejecuta cada día a las 9:17 (10:17 en verano). Lo que ha hecho se ve en la pestaña «Actions» del repositorio, y ahí mismo se puede lanzar a mano con «Run workflow». GitHub la pausa si el repositorio pasa 60 días sin ningún cambio; se vuelve a activar desde esa misma pestaña.

## Pendiente

- Alta en Bing Webmaster Tools. En Google Search Console ya está, con el `sitemap.xml` enviado.
- Enlazar la web desde IMDb, Instagram, el canal de Bugueados y la web de María Carmen.

## Montar la web en el ordenador

Solo si se cambia algo sin Claude. Hace falta Python 3.12.

```bash
pip install -r requirements.txt
python build.py --ci                   # monta la web en docs/
python tools/sync_youtube.py --dry     # enseña qué vídeos nuevos de Bugueados entrarían, sin tocar nada
```
