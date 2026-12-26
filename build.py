#!/usr/bin/env python3
"""Construye la web de Jose Jorge.

  python build.py            -> docs/ (lo que publica GitHub Pages)
  python build.py --ci       -> igual, sin Chrome: usa el CV en PDF y las imágenes para compartir de static/
  python build.py --preview  -> preview/ (vista previa para revisar en Claude)

Todo el contenido está en data/site.json. Los textos de la interfaz, en este archivo (TEXTOS).
"""
import json, shutil, subprocess, sys, zipfile, datetime
from pathlib import Path
from urllib.parse import urlparse
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent
TPL = ROOT / "templates"
FONTS = ROOT / "assets" / "fonts"
STATIC = ROOT / "static"
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or "google-chrome"

PREVIEW = "--preview" in sys.argv
CI = "--ci" in sys.argv or not (shutil.which("google-chrome") or shutil.which("chromium"))
OUT = ROOT / ("preview" if PREVIEW else "docs")

d = json.loads((ROOT / "data" / "site.json").read_text())
A = d["agencia"]

TEXTOS = {
  "es": {
    "title": "Jose Jorge, actor en Valencia | Videobook, book y contacto",
    "description": "Jose Jorge es actor en Valencia (25 a 35 años, 1,80 m). Drama, comedia y sitcom en español, valenciano e inglés. Videobook, fotos, trayectoria y contacto de su representante.",
    "og_title": "Jose Jorge, actor",
    "og_description": "Drama y comedia. Psicólogo de formación y músico de oficio. Videobook, book y contacto.",
    "og_alt": "Retrato de Jose Jorge junto a su nombre",
    "skip": "Saltar al contenido",
    "nav_label": "Secciones", "nav_videobook": "Videobook", "nav_book": "Book", "nav_cv": "Trayectoria", "nav_contact": "Contratar",
    "actor": "actor",
    "cta_reel": "Ver videobook", "cta_kit": "Descargar kit de casting", "cta_contact": "Contratar",
    "hero_alt": "Jose Jorge en primer plano, con el pelo largo y mirada a cámara",
    "ficha_label": "Datos de casting",
    "reel_lead": "Su trabajo en un vistazo. Si buscas algo concreto, debajo tienes escenas completas.",
    "reel_iframe_title": "Videobook de Jose Jorge",
    "reel_play_label": "Reproducir el videobook de Jose Jorge",
    "reel_cue": "Ver videobook",
    "reel_youtube": "Abrir el videobook en YouTube",
    "reel_youtube_short": "Videobook en YouTube",
    "scenes_title": "Escenas completas",
    "scenes_lead": "Drama. Escenas enteras para ver cómo sostiene un personaje.",
    "play": "Reproducir",
    "missing_link": "Falta el enlace de YouTube",
    "book_title": "Book",
    "book_lead": "Fotos actuales. Toca una para verla grande o descargarla en alta resolución.",
    "kit_contents": "Las 7 fotos en alta y el CV en PDF, en un solo archivo.",
    "viewer_label": "Visor de fotos", "viewer_download": "Descargar en alta", "viewer_download_baja": "Descargar foto", "close": "Cerrar", "prev": "Anterior", "next": "Siguiente",
    "cv_title": "Trayectoria",
    "cv_lead": "Cine, teatro y radio, de lo más reciente a lo más antiguo.",
    "filter_label": "Filtrar por medio", "f_all": "Todo", "f_cine": "Cine", "f_teatro": "Teatro", "f_radio": "Radio y podcast",
    "dir": "Dirección:",
    "cv_pdf": "Descargar CV en PDF",
    "training_title": "Formación",
    "casting_training": "Entrenamiento con directoras de casting",
    "craft_title": "Lo que lleva a cada personaje",
    "craft_lead": d["lane"]["es"],
    "craft_psy_t": "Psicología",
    "craft_psy": "Formado en Psicología y Sociología aplicada. Analiza a cada personaje desde dentro: qué quiere, qué esconde y por qué reacciona como reacciona.",
    "craft_music_t": "Música",
    "craft_music": "Músico multiinstrumentista y director de orquesta. Se nota en el ritmo, en la escucha y en el control del cuerpo en escena.",
    "craft_range_t": "Del drama a la sitcom",
    "craft_range": "Formado en interpretación audiovisual y en sitcom. Pasa de un drama denso a la comedia de situación con naturalidad.",
    "languages": "Idiomas", "languages_v": "Español y valenciano nativos, inglés B2",
    "bug_title": "El reportero bugueante",
    "bug_lead": "Además de actor, Jose Jorge interpreta al reportero de Bugueados: sale a la calle a preguntar de cine a desconocidos, sin guion. Es el mismo oficio aplicado a la improvisación, y está disponible para marcas, publicidad y contenido.",
    "bug_cta": "Contratar para una marca",
    "bug_youtube": "Ver Bugueados en YouTube", "bug_watch": "Ver en Bugueados",
    "bug_media_1": "Reportero, desde 2026", "bug_media_2": "Entrevistador, desde 2026", "bug_media_3": "Colaborador en Russafa Radio, desde 2025",
    "about_title": "Sobre Jose Jorge",
    "bio": [
      "Jose Jorge es actor, músico y psicólogo de formación. Vive en Valencia y trabaja en toda España. Ahora mismo está rodando dos largometrajes y varios cortometrajes.",
      "Se formó en Arte Dramático en la Escuela de Teatro y Cine OFF y en Actuación Audiovisual y Sitcom en Estudio Interactivo, y cursó el máster de Casting para Cine y TV de Actores Madrid. Ha entrenado con las directoras de casting Tonucha Vidal, Eva Leira y Yolanda Serrano.",
      "Es el protagonista del largometraje Velo Negro Escarlata, en preparación, y de varios cortometrajes, entre ellos Estaría contigo, premiado en festivales de Estados Unidos y Canadá. En teatro, en 2026, ha sido el pianista protagonista de Desafinadas y ha hecho las comedias Juan, Pedro y Andrés y Orgasmo.",
      "Habla español y valenciano como lenguas nativas e inglés con nivel B2. Toca el piano, el trombón y el bombardino, canta, compone y dirige orquesta.",
    ],
    "faq_title": "Preguntas frecuentes",
    "faq": [
      ("¿Dónde vive Jose Jorge y dónde puede trabajar?", "Vive en Valencia y trabaja como local en toda España. Tiene nacionalidad española y pasaporte de la Unión Europea."),
      ("¿Qué edades puede interpretar?", "De 25 a 35 años. Mide 1,80 m, tiene los ojos marrones y el pelo castaño y largo."),
      ("¿Qué idiomas habla?", "Español y valenciano como lenguas nativas, e inglés con nivel B2."),
      ("¿Quién le representa?", f"Su representante es {A['name']}: {A['email']}, teléfono {A['phone']}."),
      ("¿Cómo le pido un self-tape?", "Con el botón «Pedir self-tape» de la sección Contratar. Se prepara un email a su representante con el proyecto, el personaje y la fecha límite. Jose Jorge lo envía en 24 horas."),
      ("¿Se le puede contratar como reportero o creador de contenido?", "Sí. Para marcas, publicidad y contenido con el personaje del reportero bugueante, escribe a josejorgeactor@gmail.com o por WhatsApp al +34 610 45 77 12."),
      ("¿Puede rodar fuera de España?", "Sí. Tiene disponibilidad inmediata, coche propio y puede viajar para rodar en otros países."),
    ],
    "contact_title": "Contratar",
    "contact_lead": "Para ficción, a través de su representante. Para marcas y contenido, contacto directo.",
    "via_fiction": "Cine, series y teatro",
    "phone": "Teléfono",
    "mail_subject": "Propuesta para Jose Jorge",
    "selftape_cta": "Pedir self-tape", "selftape_time": "Lo envía en 24 horas.",
    "st_subject": "Self-tape: {proyecto} – Jose Jorge",
    "st_body": "Hola, María Carmen:\\n\\nNos gustaría recibir un self-tape de Jose Jorge.\\n\\nProyecto: {proyecto}\\nPersonaje: {personaje}\\nFecha límite: {fecha}\\nCasting o productora: {casting}\\n\\nGracias.",
    "st_project": "Proyecto", "st_role": "Personaje", "st_deadline": "Fecha límite", "st_deadline_ph": "Ej.: viernes 28",
    "st_from": "Casting o productora", "st_send": "Preparar email",
    "st_hint": "Se abre tu programa de correo con el email listo para enviar a su representante.",
    "via_brands": "Marcas, publicidad y Bugueados",
    "via_brands_who": "Contacto directo con Jose Jorge",
    "mail_subject_brands": "Colaboración con Jose Jorge",
    "missing_direct": "Falta el email directo",
    "footer_line": "Actor en Valencia. Drama, comedia y sitcom en español, valenciano e inglés.",
    "other_lang": "English version", "yt_note": "Al pulsar un vídeo se carga desde YouTube, que puede guardar datos en tu navegador.", "yt_note_link": "Privacidad y cookies", "yt_note_href": "privacidad.html", "legal_links": [("Aviso legal", "aviso-legal.html"), ("Privacidad y cookies", "privacidad.html")],
    "dock_label": "Accesos rápidos", "dock_reel": "Videobook", "dock_kit": "Kit", "dock_contact": "Contratar",
  },
  "en": {
    "title": "Jose Jorge, Spanish actor based in Valencia | Showreel, headshots and contact",
    "description": "Jose Jorge is a Spanish actor based in Valencia (playing age 25–35, 1.80 m). Drama, comedy and sitcom in Spanish, Valencian and English. Showreel, headshots, credits and agent contact.",
    "og_title": "Jose Jorge, actor",
    "og_description": "Drama and comedy. Trained in psychology, a musician by craft. Showreel, headshots and contact.",
    "og_alt": "Portrait of Jose Jorge next to his name",
    "skip": "Skip to content",
    "nav_label": "Sections", "nav_videobook": "Showreel", "nav_book": "Headshots", "nav_cv": "Credits", "nav_contact": "Book him",
    "actor": "actor",
    "cta_reel": "Watch showreel", "cta_kit": "Download casting kit", "cta_contact": "Book him",
    "hero_alt": "Close-up of Jose Jorge with long hair, looking at the camera",
    "ficha_label": "Casting details",
    "reel_lead": "His work at a glance. Full scenes are below if you need something specific.",
    "reel_iframe_title": "Jose Jorge showreel",
    "reel_play_label": "Play Jose Jorge's showreel",
    "reel_cue": "Watch showreel",
    "reel_youtube": "Open the showreel on YouTube",
    "reel_youtube_short": "Showreel on YouTube",
    "scenes_title": "Full scenes",
    "scenes_lead": "Drama. Complete scenes to see how he carries a character.",
    "play": "Play",
    "missing_link": "YouTube link missing",
    "book_title": "Headshots",
    "book_lead": "Current photos. Tap one to see it large or download it in high resolution.",
    "kit_contents": "All 7 high-resolution photos and the CV as a PDF, in one file.",
    "viewer_label": "Photo viewer", "viewer_download": "Download high-res", "viewer_download_baja": "Download photo", "close": "Close", "prev": "Previous", "next": "Next",
    "cv_title": "Credits",
    "cv_lead": "Film, theatre and radio, most recent first.",
    "filter_label": "Filter by medium", "f_all": "All", "f_cine": "Film", "f_teatro": "Theatre", "f_radio": "Radio and podcast",
    "dir": "Director:",
    "cv_pdf": "Download CV (PDF)",
    "training_title": "Training",
    "casting_training": "Coaching with casting directors",
    "craft_title": "What he brings to a character",
    "craft_lead": d["lane"]["en"],
    "craft_psy_t": "Psychology",
    "craft_psy": "Trained in Psychology and Applied Sociology. He builds each character from the inside: what they want, what they hide and why they react the way they do.",
    "craft_music_t": "Music",
    "craft_music": "A multi-instrumentalist and orchestral conductor. It shows in his timing, his listening and his physical control on set.",
    "craft_range_t": "From drama to sitcom",
    "craft_range": "Trained in screen acting and sitcom. He moves from heavy drama to situational comedy with ease.",
    "languages": "Languages", "languages_v": "Spanish and Valencian (native), English (B2)",
    "bug_title": "The Bugueados street reporter",
    "bug_lead": "Besides acting, Jose Jorge plays the street reporter of Bugueados, a video podcast that quizzes strangers about film with no script. It is the same craft applied to improvisation, and he is available for brands, advertising and content.",
    "bug_cta": "Book him for a brand",
    "bug_youtube": "Watch Bugueados on YouTube", "bug_watch": "Watch on Bugueados",
    "bug_media_1": "Street reporter, since 2026", "bug_media_2": "Interviewer, since 2026", "bug_media_3": "Contributor on Russafa Radio, since 2025",
    "about_title": "About Jose Jorge",
    "bio": [
      "Jose Jorge is a Spanish actor and musician with a background in psychology. He is based in Valencia and works anywhere in Spain. He is currently shooting two feature films and several shorts.",
      "He trained in Dramatic Arts at the OFF School of Theatre and Film and in Screen Acting and Sitcom at Estudio Interactivo, and completed the Film and TV Casting master's at Actores Madrid. He has coached with casting directors Tonucha Vidal, Eva Leira and Yolanda Serrano.",
      "He plays the lead in the feature film Velo Negro Escarlata, currently in pre-production, and in several short films, including Estaría contigo, an award winner at festivals in the United States and Canada. On stage in 2026 he played the lead, a pianist, in Desafinadas, and appeared in the comedies Juan, Pedro y Andrés and Orgasmo.",
      "He is a native speaker of Spanish and Valencian and speaks English at B2 level. He plays piano, trombone and euphonium, sings, composes and conducts.",
    ],
    "faq_title": "Frequently asked questions",
    "faq": [
      ("Where is Jose Jorge based and where can he work?", "He is based in Valencia and works as a local hire anywhere in Spain. He is a Spanish national with an EU passport."),
      ("What is his playing age?", "25 to 35. He is 1.80 m (5′11″) tall, with brown eyes and long brown hair."),
      ("Which languages does he speak?", "Spanish and Valencian as native languages, and English at B2 level."),
      ("Who represents him?", f"His agent is {A['name']}: {A['email']}, phone {A['phone']}."),
      ("How do I request a self-tape?", "Use the “Request a self-tape” button in the Book him section. It prepares an email to his agent with the project, the role and the deadline. Jose Jorge sends it within 24 hours."),
      ("Can he be hired as a reporter or content creator?", "Yes. For brands, advertising and content with the Bugueados reporter character, email josejorgeactor@gmail.com or WhatsApp +34 610 45 77 12."),
      ("Can he shoot outside Spain?", "Yes. He is available immediately, has his own car and can travel to shoot abroad."),
    ],
    "contact_title": "Book Jose Jorge",
    "contact_lead": "For film, TV and theatre, through his agent. For brands and content, contact him directly.",
    "via_fiction": "Film, TV and theatre",
    "phone": "Phone",
    "mail_subject": "Enquiry for Jose Jorge",
    "selftape_cta": "Request a self-tape", "selftape_time": "He sends it within 24 hours.",
    "st_subject": "Self-tape request: {proyecto} – Jose Jorge",
    "st_body": "Hello María Carmen,\\n\\nWe would like to request a self-tape from Jose Jorge.\\n\\nProject: {proyecto}\\nRole: {personaje}\\nDeadline: {fecha}\\nCasting office or production: {casting}\\n\\nThank you.",
    "st_project": "Project", "st_role": "Role", "st_deadline": "Deadline", "st_deadline_ph": "E.g. Friday 28th",
    "st_from": "Casting office or production", "st_send": "Prepare email",
    "st_hint": "Your email app opens with the message ready to send to his agent.",
    "via_brands": "Brands, advertising and Bugueados",
    "via_brands_who": "Direct contact with Jose Jorge",
    "mail_subject_brands": "Collaboration with Jose Jorge",
    "missing_direct": "Direct email missing",
    "footer_line": "Spanish actor based in Valencia. Drama, comedy and sitcom in Spanish, Valencian and English.",
    "other_lang": "Versión en español", "yt_note": "Videos load from YouTube when you press them, and YouTube may store data in your browser.", "yt_note_link": "Privacy and cookies", "yt_note_href": "privacy.html", "legal_links": [("Legal notice", "legal-notice.html"), ("Privacy and cookies", "privacy.html")],
    "dock_label": "Quick links", "dock_reel": "Showreel", "dock_kit": "Kit", "dock_contact": "Book him",
  },
}


MESES = {"es": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sept", "oct", "nov", "dic"],
         "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sept", "Oct", "Nov", "Dec"]}
NUM = {"es": ["cero", "un", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce"],
       "en": ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]}
HOY = datetime.date.today()

TEXTOS["es"].update({
  "preview_note": "Vista previa: el dominio definitivo aún no está activo.",
  "modo_label": "Elige el registro", "modo_drama": "Drama", "modo_comedia": "Comedia",
  "nav_videos": "Vídeos", "nav_book": "Book", "nav_cv": "Trayectoria", "nav_contact": "Contratar",
  "live": "Rodando ahora", "other_lang_short": "EN", "hero_label": "Presentación",
  "hero_kicker_drama": "Actor de drama y comedia", "lead_in": "Protagonista de", "hero_awards": "{n} premios internacionales", "hero_awards_title": "Ver los premios",
  "hero_kicker_comedia": "Actor de comedia y reportero de calle", "es_el_reportero": "es el reportero de",
  "hero_lead_comedia": "Sale a la calle a preguntar de cine a desconocidos, sin guion. Comedia de situación, improvisación y publicidad. Máster en Sitcom.",
  "cta_bug": "Ver Bugueados", "cta_brand": "Contratar para tu marca", "cta_kit_short": "Kit de casting",
  "sticker_alt": "Ilustración de Jose Jorge señalando a cámara con un micrófono amarillo",
  "pcard_alt": "Jose Jorge con micrófono rojo entrevistando a una chica en la calle", "pcard_watch": "Ver el episodio",
  "ticker_drama": ["RODANDO DOS LARGOMETRAJES", "SELF-TAPE EN 24 HORAS", "CORTOS PREMIADOS EN EE. UU. Y CANADÁ", "ESPAÑOL, VALENCIANO E INGLÉS", "LOCAL EN TODA ESPAÑA"],
  "ticker_comedia": ["REPORTERO DE BUGUEADOS", "{n} VÍDEOS EN LA CALLE", "IMPROVISACIÓN SIN GUION", "DISPONIBLE PARA MARCAS", "MÁSTER EN SITCOM"],
  "ficha_corta": [("Edad de juego", "25 a 35 años"), ("Altura, ojos y pelo", "1,80 m, marrones, castaño largo"), ("Vive en", "Valencia, local en toda España"), ("Idiomas", "Español, valenciano, inglés B2")],
  "videos_title": "VÍDEOS", "videos_sub_drama": "Videobook, escenas completas y tráileres", "videos_sub_comedia": "Bugueados, marcas y radio",
  "nuevo": "Nuevo", "more_videos": "VÍDEOS MÁS", "more_videos_sub": "Todos los de Bugueados, más abajo",
  "book_title": "BOOK", "book_sub": "Fotos actuales en alta resolución",
  "kit_contents": "Las {n} fotos en alta y el CV en PDF, en un solo archivo.",
  "bug_note": "Entrevistas de cine en la calle, sin guion. En colaboración con Russafa Ràdio y el programa Luces, Cámara, Radio.",
  "bug_title_up": "EL REPORTERO BUGUEANTE",
  "bug_lead2": "Pregunta de cine a desconocidos, improvisa con lo que le contestan, se cuela en eventos y hasta se disfraza de Drácula. Un personaje propio que también se puede contratar para marcas, publicidad y contenido.",
  "bug_count": "{n} vídeos en YouTube", "bug_chip2": "Humor sin guion", "bug_chip3": "Disponible para marcas",
  "bug_youtube": "Ver el canal en YouTube", "wall_label": "Últimos vídeos de Bugueados", "bug_all": "Ver los {n} vídeos en YouTube",
  "awards_title": "PREMIOS Y FESTIVALES", "awards_sub": "{n} premios para sus cortometrajes",
  "cv_title_up": "TRAYECTORIA",
  "c_proyectos": "proyectos en cine, teatro, radio y calle", "c_peliculas": "películas y cortometrajes",
  "c_premios": "premios internacionales para sus cortos", "c_largos": "largometrajes en rodaje ahora",
  "col_cine": "CINE", "col_teatro": "TEATRO", "col_radio": "RADIO, PODCAST Y CALLE",
  "corto_premiado": "Corto premiado", "reparto": "reparto",
  "training_title_up": "FORMACIÓN", "imdb": "Ficha en IMDb",
  "about_title_up": "SOBRE JOSE JORGE", "faq_title_up": "ANTES DE LLAMAR", "contact_title_up": "CONTRATAR",
  "via_fiction_up": "CINE, SERIES Y TEATRO", "selftape_time_short": "en 24 horas", "via_brands_up": "MARCAS Y BUGUEADOS",
  "wa_cta": "Escribir por WhatsApp", "wa_text": "Hola, Jose Jorge. Te escribo desde tu web por una colaboración.",
  "player_label": "Reproductor de vídeo", "open_youtube": "Ver en YouTube",
})
TEXTOS["en"].update({
  "preview_note": "Preview: the final domain is not live yet.",
  "modo_label": "Choose a register", "modo_drama": "Drama", "modo_comedia": "Comedy",
  "nav_videos": "Videos", "nav_book": "Headshots", "nav_cv": "Credits", "nav_contact": "Book him",
  "live": "Shooting now", "other_lang_short": "ES", "hero_label": "Introduction",
  "hero_kicker_drama": "Actor for drama and comedy", "lead_in": "Lead in", "hero_awards": "{n} international awards", "hero_awards_title": "See the awards",
  "hero_kicker_comedia": "Comedy actor and street reporter", "es_el_reportero": "is the street reporter of",
  "hero_lead_comedia": "He takes to the streets to quiz strangers about film, with no script. Situational comedy, improvisation and advertising. Master's in Sitcom.",
  "cta_bug": "Watch Bugueados", "cta_brand": "Book him for your brand", "cta_kit_short": "Casting kit",
  "sticker_alt": "Illustration of Jose Jorge pointing at the camera with a yellow microphone",
  "pcard_alt": "Jose Jorge with a red microphone interviewing a young woman in the street", "pcard_watch": "Watch the episode",
  "ticker_drama": ["SHOOTING TWO FEATURE FILMS", "SELF-TAPE WITHIN 24 HOURS", "AWARD-WINNING SHORTS IN THE USA AND CANADA", "SPANISH, VALENCIAN AND ENGLISH", "LOCAL HIRE ANYWHERE IN SPAIN"],
  "ticker_comedia": ["BUGUEADOS STREET REPORTER", "{n} STREET VIDEOS", "UNSCRIPTED IMPROVISATION", "AVAILABLE FOR BRANDS", "MASTER'S IN SITCOM"],
  "ficha_corta": [("Playing age", "25 to 35"), ("Height, eyes and hair", "1.80 m, brown eyes, long brown hair"), ("Based in", "Valencia, local hire across Spain"), ("Languages", "Spanish, Valencian, English B2")],
  "videos_title": "VIDEOS", "videos_sub_drama": "Showreel, full scenes and trailers", "videos_sub_comedia": "Bugueados, brands and radio",
  "nuevo": "New", "more_videos": "MORE VIDEOS", "more_videos_sub": "All Bugueados videos, further down",
  "book_title": "HEADSHOTS", "book_sub": "Current photos in high resolution",
  "kit_contents": "All {n} high-resolution photos and the CV as a PDF, in one file.",
  "bug_note": "Unscripted street interviews about film. In collaboration with Russafa Ràdio and the show Luces, Cámara, Radio.",
  "bug_title_up": "THE BUGUEADOS STREET REPORTER",
  "bug_lead2": "He quizzes strangers about film, improvises with whatever they answer, sneaks into events and even dresses up as Dracula. A character of his own who can also be hired for brands, advertising and content.",
  "bug_count": "{n} videos on YouTube", "bug_chip2": "Unscripted humour", "bug_chip3": "Available for brands",
  "bug_youtube": "Watch the channel on YouTube", "wall_label": "Latest Bugueados videos", "bug_all": "See all {n} videos on YouTube",
  "awards_title": "AWARDS AND FESTIVALS", "awards_sub": "{n} awards for his short films",
  "cv_title_up": "CREDITS",
  "c_proyectos": "projects in film, theatre, radio and the street", "c_peliculas": "feature and short films",
  "c_premios": "international awards for his shorts", "c_largos": "feature films shooting now",
  "col_cine": "FILM", "col_teatro": "THEATRE", "col_radio": "RADIO, PODCAST AND STREET",
  "corto_premiado": "Award-winning short", "reparto": "cast",
  "training_title_up": "TRAINING", "imdb": "IMDb profile",
  "about_title_up": "ABOUT JOSE JORGE", "faq_title_up": "BEFORE YOU CALL", "contact_title_up": "BOOK HIM",
  "via_fiction_up": "FILM, TV AND THEATRE", "selftape_time_short": "within 24 hours", "via_brands_up": "BRANDS AND BUGUEADOS",
  "wa_cta": "Message on WhatsApp", "wa_text": "Hi Jose Jorge, I'm writing from your website about a collaboration.",
  "player_label": "Video player", "open_youtube": "Watch on YouTube",
})


def dur_txt(s):
    """Duración para leer. Vacía si aún no se sabe (YouTube no siempre la da a la primera)."""
    s = int(s or 0)
    if not s:
        return ""
    if s >= 3600:
        return f"{s // 3600} h" if s % 3600 < 300 else f"{s // 3600} h {s % 3600 // 60} min"
    return f"{s // 60}:{s % 60:02d}"


def dur_iso(s):
    s = int(s or 0)
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return "PT" + (f"{h}H" if h else "") + (f"{m}M" if m else "") + f"{x}S"


def fecha(iso, L):
    y, m, dd = (int(x) for x in iso.split("-"))
    return f"{dd} {MESES[L][m - 1]} {y}"


def es_nuevo(iso, dias=21):
    try:
        return (HOY - datetime.date.fromisoformat(iso)).days <= dias
    except Exception:
        return False


def poster_key(v, M):
    bn = "-bn" if v["cat"] == "drama" else ""
    p = v["poster"]
    name = p[6:] if p.startswith("photo:") else (p[3:] if p.startswith("yt:") else v["yt"])
    key = f"v-{name}{bn}"
    return key if key in M else "bug-sticker"


def contexto(L, M):
    T = TEXTOS[L]
    eps = sorted(d["bugueados"]["episodes"], key=lambda e: e["date"], reverse=True)
    total = len(eps)
    epids = {e["yt"] for e in eps}
    vids = {}
    for cat in ("drama", "comedia"):
        g = {"main": None, "side": [], "row": []}
        for v in d["videos"]:
            if v["cat"] != cat:
                continue
            item = {"yt": v["yt"], "title": v["title"][L], "meta": f"{v['meta'][L]} · {dur_txt(v['dur'])}",
                    "badge": (v.get("badge") or {}).get(L, ""), "nuevo": es_nuevo(v["date"]), "img": poster_key(v, M)}
            if v["slot"] == "main":
                g["main"] = item
            else:
                g[v["slot"]].append(item)
        vids[cat] = g
    shown = {v["yt"] for v in d["videos"] if v["cat"] == "comedia"}
    more = len(epids - shown)
    lista = []
    for e in eps[: d["bugueados"]["mostrar"]]:
        key = f"v-{e['yt']}"
        lista.append({"yt": e["yt"], "title": e["title"], "dur": dur_txt(e["dur"]), "date": e["date"],
                      "date_txt": fecha(e["date"], L), "nuevo": es_nuevo(e["date"], 14),
                      "img": key if key in M else "bug-sticker"})
    hc = next(e for e in eps if e["yt"] == d["bugueados"]["hero_card"])
    hero_card = {"yt": hc["yt"], "title": hc["title"], "img": f"v-{hc['yt']}" if f"v-{hc['yt']}" in M else "bug-sticker"}

    def role_line(c):
        kind = T["corto_premiado"] if c.get("premios") else c["kind"][L]
        if c.get("status") and c["cat"] != "radio":
            kind += f", {c['status'][L]}"
        role = c.get("role"); role = role[L] if isinstance(role, dict) else role
        rt = c.get("roletype"); rt = rt[L].lower() if rt else None
        if c["cat"] == "radio":
            quien = c["status"][L] if c.get("status") else ""
        elif role and rt:
            quien = f"{role}, {rt}"
        else:
            quien = role or rt or T["reparto"]
        return f"{kind} · {quien}" if quien else kind
    columnas = []
    for cat, titulo in (("cine", T["col_cine"]), ("teatro", T["col_teatro"]), ("radio", T["col_radio"])):
        items = [{"t": c["title"], "r": role_line(c), "y": c["year"] or ""} for c in d["credits"] if c["cat"] == cat]
        columnas.append({"titulo": titulo, "lista": items})
    titulos = [c["title"].upper() for c in d["credits"]]
    n_prem = sum(c.get("premios", 0) for c in d["credits"])
    cifras = [(len(d["credits"]), T["c_proyectos"]),
              (sum(1 for c in d["credits"] if c["cat"] == "cine"), T["c_peliculas"]),
              (n_prem, T["c_premios"]),
              (d["rodando"]["largometrajes"], T["c_largos"])]
    n_txt = NUM[L][n_prem] if n_prem < len(NUM[L]) else str(n_prem)
    return {"vids": vids, "more_count": more, "episodes": lista, "total_ep": total, "hero_card": hero_card,
            "columnas": columnas, "fila1": titulos[0::2], "fila2": titulos[1::2], "cifras": cifras,
            "n_premios_txt": n_txt[:1].upper() + n_txt[1:],
            "ticker_comedia": [w.format(n=total) for w in T["ticker_comedia"]]}


def todos_los_videos(L):
    """Todos los vídeos de la web, sin repetir, para los datos estructurados y el sitemap."""
    out, seen = [], set()
    for v in d["videos"]:
        if v["yt"] in seen:
            continue
        seen.add(v["yt"])
        out.append({"yt": v["yt"], "name": f"{v['title'][L]} | Jose Jorge", "desc": f"{v['meta'][L]}. {d['name']}, {TEXTOS[L]['actor']}.",
                    "date": v["date"], "dur": v["dur"], "key": None})
    for e in d["bugueados"]["episodes"]:
        if e["yt"] in seen:
            continue
        seen.add(e["yt"])
        desc = ("Vídeo de Bugueados con Jose Jorge como reportero de calle." if L == "es"
                else "Bugueados video with Jose Jorge as the street reporter.")
        out.append({"yt": e["yt"], "name": e["title"], "desc": desc, "date": e["date"], "dur": e["dur"], "key": None})
    return out


def jsonld(L, canonical):
    site = d["site_url"]
    T = TEXTOS[L]
    person = {
        "@type": "Person", "@id": f"{site}/#person",
        "name": d["name"], "alternateName": d["alternate_names"],
        "givenName": "Jose", "familyName": "Jorge",
        "jobTitle": "Actor", "description": d["tagline"][L],
        "url": f"{site}/", "image": f"{site}/img/hero-1400.jpg",
        "gender": "Male",
        "height": {"@type": "QuantitativeValue", "value": 180, "unitCode": "CMT"},
        "nationality": {"@type": "Country", "name": "Spain" if L == "en" else "España"},
        "homeLocation": {"@type": "Place", "name": "Valencia, Spain" if L == "en" else "Valencia, España"},
        "knowsLanguage": [
            {"@type": "Language", "name": "Spanish" if L == "en" else "Español", "alternateName": "es"},
            {"@type": "Language", "name": "Valencian" if L == "en" else "Valenciano", "alternateName": "ca"},
            {"@type": "Language", "name": "English" if L == "en" else "Inglés", "alternateName": "en"},
        ],
        "knowsAbout": (["Acting", "Drama", "Comedy", "Sitcom", "Improvisation", "Street interviews", "Music", "Orchestral conducting", "Psychology"] if L == "en"
                       else ["Interpretación", "Drama", "Comedia", "Sitcom", "Improvisación", "Entrevistas de calle", "Música", "Dirección de orquesta", "Psicología"]),
        "alumniOf": [{"@type": "EducationalOrganization", "name": n} for n in
                     ["Escuela de Teatro y Cine OFF", "Estudio Interactivo", "Actores Madrid"]],
        "award": [f"{p['award'][L]}, {p['fest']} ({p['film']})" for p in d["premios"]],
        "sameAs": [d["links"]["imdb"], d["links"]["instagram"], d["bugueados"]["url"]],
    }
    graph = [
        {"@type": "ProfilePage", "@id": f"{canonical}#page", "url": canonical, "name": T["title"],
         "inLanguage": L, "dateModified": d["updated"], "mainEntity": {"@id": f"{site}/#person"},
         "isPartOf": {"@id": f"{site}/#website"}},
        {"@type": "WebSite", "@id": f"{site}/#website", "url": f"{site}/", "name": d["name"], "inLanguage": ["es", "en"]},
        person,
    ]
    for v in todos_los_videos(L):
        graph.append({
            "@type": "VideoObject", "@id": f"{site}/#video-{v['yt']}",
            "name": v["name"], "description": v["desc"],
            "thumbnailUrl": [f"https://i.ytimg.com/vi/{v['yt']}/maxresdefault.jpg", f"https://i.ytimg.com/vi/{v['yt']}/hqdefault.jpg"],
            "uploadDate": v["date"], **({"duration": dur_iso(v["dur"])} if v["dur"] else {}),
            "embedUrl": f"https://www.youtube.com/embed/{v['yt']}", "url": f"https://www.youtube.com/watch?v={v['yt']}",
            "inLanguage": "es", "actor": {"@id": f"{site}/#person"},
        })
    graph.append({"@type": "FAQPage", "@id": f"{canonical}#faq", "inLanguage": L,
                  "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in T["faq"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render_pages(M):
    env = Environment(loader=FileSystemLoader(TPL), autoescape=True, trim_blocks=True, lstrip_blocks=True)
    tpl = env.get_template("page.html.j2")
    css_tpl = env.from_string((TPL / "site.css").read_text())
    js = (TPL / "site.js").read_text()
    from markupsafe import Markup
    for L, base, path in [("es", "", OUT / "index.html"), ("en", "../", OUT / "en" / "index.html")]:
        T = dict(TEXTOS[L]); T["kit_contents"] = T["kit_contents"].format(n=len(d["photos"]))
        # Book visible (las fotos con "solo_kit" van en el kit pero no se ven) y hueco que ocupa el botón del kit
        book = [p for p in d["photos"] if not p.get("solo_kit")]
        # «En alta» solo si es verdad: se ajusta solo cuando se cambia una foto pequeña por su original
        baja = {p["id"] for p in book if M[p["id"]]["sizes"][-1][0] < 960}
        if baja:
            T["kit_contents"] = T["kit_contents"].replace(" fotos en alta", " fotos").replace(" high-resolution photos", " photos")
        hueco = {c: c - len(book) % c for c in (5, 4, 2)}
        canonical = d["site_url"] + ("/" if L == "es" else "/en/")
        other = "en/" if L == "es" else "../"
        css = css_tpl.render(base=base)
        html = tpl.render(L=L, T=T, d=d, M=M, book=book, hueco=hueco, baja=baja, C=contexto(L, M), base=base, canonical=canonical, other_url=other,
                          preview=PREVIEW, css=Markup(css), js=Markup(js), jsonld=Markup(jsonld(L, canonical)))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html)
        print("página", path.relative_to(ROOT), f"{len(html)/1024:.0f} KB")


# Páginas legales: (nombre del texto en templates/legal/, idioma) -> (título, ruta). Los datos del titular, en data/site.json (legal)
LEGALES = {("aviso", "es"): ("Aviso legal", "aviso-legal.html"), ("privacidad", "es"): ("Privacidad y cookies", "privacidad.html"),
           ("aviso", "en"): ("Legal notice", "en/legal-notice.html"), ("privacidad", "en"): ("Privacy and cookies", "en/privacy.html")}


def render_legales():
    env = Environment(loader=FileSystemLoader(TPL), autoescape=True, trim_blocks=True, lstrip_blocks=True)
    tpl = env.get_template("legal.html.j2")
    # NIF del titular: solo sale en las páginas legales si alguien lo escribe en data/nif.txt
    f_nif = ROOT / "data" / "nif.txt"
    nif = f_nif.read_text(encoding="utf-8-sig").strip() if f_nif.exists() else ""
    y, m, dia = d["legal"]["actualizado"].split("-")
    meses = {"es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
             "en": "January February March April May June July August September October November December".split()}
    for (cual, L), (titulo, ruta) in LEGALES.items():
        otro = "en" if L == "es" else "es"
        mes = meses[L][int(m) - 1]
        html = tpl.render(L=L, otro_L=otro, d=d, nif=nif, titulo=titulo, ruta=ruta, otra_ruta=LEGALES[(cual, otro)][1],
                          base="" if L == "es" else "../", inicio="index.html" if PREVIEW else "./",
                          host=urlparse(d["site_url"]).netloc, cuerpo=f"legal/{cual}-{L}.html",
                          fecha=f"{int(dia)} de {mes} de {y}" if L == "es" else f"{int(dia)} {mes} {y}",
                          enlaces=[(t, r.split("/")[-1]) for (c, l), (t, r) in LEGALES.items() if l == L])
        (OUT / ruta).write_text(html)
    print("páginas legales:", len(LEGALES))


def chrome(args):
    subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--virtual-time-budget=4000", *args], check=True, capture_output=True, timeout=120)


def render_cv_og(M):
    """CV en PDF e imagen para compartir. Necesita Chrome; si no lo hay, usa la última versión guardada en static/."""
    (OUT / "descargas").mkdir(parents=True, exist_ok=True)
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    if CI:
        for sub in ("descargas", "img"):
            for f in (STATIC / sub).glob("*"):
                shutil.copy(f, OUT / sub / f.name)
        print("cv + og: copiados de static/")
        return
    env = Environment(loader=FileSystemLoader(TPL), autoescape=True)
    work = ROOT / "build-tmp"; work.mkdir(exist_ok=True)
    fonts = {k: (FONTS / f).as_uri() for k, f in {"bs9": "bigshoulders-900.woff2", "bs7": "bigshoulders-700.woff2",
             "i4": "instrument-400.woff2", "i6": "instrument-600.woff2", "i7": "instrument-700.woff2", "bi": "bodoni-italic.woff2"}.items()}
    img = (ROOT / "docs" / "img").as_uri()
    for L in ("es", "en"):
        T = TEXTOS[L]
        html = env.get_template("cv.html.j2").render(L=L, T=T, d=d, fonts=fonts, img=img)
        f = work / f"cv-{L}.html"; f.write_text(html)
        out = OUT / "descargas" / f"cv-jose-jorge-{L}.pdf"
        chrome([f"--print-to-pdf={out}", "--no-pdf-header-footer", f.as_uri()])
        html = env.get_template("og.html.j2").render(L=L, T=T, d=d, fonts=fonts, img=img)
        f = work / f"og-{L}.html"; f.write_text(html)
        png = work / f"og-{L}.png"
        chrome([f"--screenshot={png}", "--window-size=1200,630", f.as_uri()])
        from PIL import Image
        Image.open(png).convert("RGB").save(OUT / "img" / f"og-{L}.jpg", quality=88, optimize=True, progressive=True)
        for sub, name in (("descargas", out.name), ("img", f"og-{L}.jpg")):
            (STATIC / sub).mkdir(parents=True, exist_ok=True)
            shutil.copy(OUT / sub / name, STATIC / sub / name)
        print("cv + og", L)


def extras():
    site = d["site_url"]
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site}/sitemap.xml\n")
    from xml.sax.saxutils import escape as x
    urls = ""
    for L, loc in (("es", f"{site}/"), ("en", f"{site}/en/")):
        vids = ""
        for v in todos_los_videos(L):
            vids += (f"    <video:video>\n      <video:thumbnail_loc>https://i.ytimg.com/vi/{v['yt']}/hqdefault.jpg</video:thumbnail_loc>\n"
                     f"      <video:title>{x(v['name'])}</video:title>\n      <video:description>{x(v['desc'])}</video:description>\n"
                     f"      <video:player_loc>https://www.youtube.com/embed/{v['yt']}</video:player_loc>\n"
                     + (f"      <video:duration>{int(v['dur'])}</video:duration>\n" if v["dur"] else "") +
                     f"      <video:publication_date>{v['date']}</video:publication_date>\n    </video:video>\n")
        urls += (f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{d['updated']}</lastmod>\n"
                 f"    <xhtml:link rel=\"alternate\" hreflang=\"es\" href=\"{site}/\"/>\n"
                 f"    <xhtml:link rel=\"alternate\" hreflang=\"en\" href=\"{site}/en/\"/>\n"
                 f"    <xhtml:link rel=\"alternate\" hreflang=\"x-default\" href=\"{site}/\"/>\n{vids}  </url>\n")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" '
        'xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n' + urls + "</urlset>\n")

    def line(c):
        bits = [c["kind"]["es"]]
        if c.get("status"): bits.append(c["status"]["es"])
        role = c.get("role"); role = role["es"] if isinstance(role, dict) else role
        if role: bits.append(f"personaje: {role}")
        if c.get("roletype"): bits.append(c["roletype"]["es"].lower())
        if c.get("premios"): bits.append(f"{c['premios']} premios en festivales")
        return f"- {c['year'] or ''} *{c['title']}* ({', '.join(bits)})"
    ficha = "\n".join(f"- {f['es'][0]}: {f['es'][1]}" for f in d["ficha"])
    vids = "\n".join(f"- [{v['title']['es']}](https://www.youtube.com/watch?v={v['yt']}): {v['meta']['es']}, {dur_txt(v['dur'])}" for v in d["videos"])
    eps = "\n".join(f"- {e['date']} [{e['title']}](https://www.youtube.com/watch?v={e['yt']})" + (f", {dur_txt(e['dur'])}" if e["dur"] else "")
                    for e in sorted(d["bugueados"]["episodes"], key=lambda e: e["date"], reverse=True))
    prem = "\n".join(f"- {p['award']['es']}, {p['fest']} ({p['pais']['es']}), por {p['film']}" for p in d["premios"])
    llms = f"""# Jose Jorge

> Jose Jorge es un actor español con base en Valencia. Edad de juego de 25 a 35 años, 1,80 m. Drama, comedia y sitcom en español y valenciano (nativo) e inglés (B2). Psicólogo de formación y músico. También es el reportero de calle de Bugueados, un videopodcast de humor sobre cine. Le representa {A['name']}.

## Datos de casting
{ficha}

## Enlaces principales
- [Web oficial en español]({site}/): vídeos, book, trayectoria y contacto
- [Official website in English]({site}/en/)
- [Videobook en YouTube]({d['links']['videobook_youtube']})
- [IMDb]({d['links']['imdb']})
- [Instagram]({d['links']['instagram']})
- [Canal de Bugueados en YouTube]({d['bugueados']['url']})
- [CV en PDF]({site}/descargas/cv-jose-jorge-es.pdf)

## Contacto
- Cine, series y teatro: {A['name']}, {A['email']}, {A['phone']}
- Marcas, publicidad y contenido (reportero de Bugueados): {d['directo']['email']}, WhatsApp {d['directo']['whatsapp']}

## Vídeos de interpretación
{vids}

## Premios de sus cortometrajes
{prem}
- {d['selecciones']['es']}

## Cine
{chr(10).join(line(c) for c in d['credits'] if c['cat'] == 'cine')}

## Teatro
{chr(10).join(line(c) for c in d['credits'] if c['cat'] == 'teatro')}

## Radio, podcast y calle
{chr(10).join(line(c) for c in d['credits'] if c['cat'] == 'radio')}

## Bugueados: vídeos como reportero de calle ({len(d['bugueados']['episodes'])})
{eps}

## Formación
{chr(10).join('- ' + f['es'] for f in d['formacion'])}
- Entrenamiento con las directoras de casting {', '.join(d['entrenamiento_casting'])}

Actualizado: {d['updated']}
"""
    (OUT / "llms.txt").write_text(llms)

    (OUT / "_headers").unlink(missing_ok=True)
    # GitHub Pages: sin Jekyll, y el dominio propio en CNAME cuando site_url deja de ser github.io
    (OUT / ".nojekyll").write_text("")
    host = urlparse(d["site_url"]).netloc
    if host.endswith("github.io"):
        (OUT / "CNAME").unlink(missing_ok=True)
    else:
        (OUT / "CNAME").write_text(host + "\n")
    (OUT / "404.html").write_text("""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Página no encontrada | Jose Jorge</title><meta name="robots" content="noindex"><style>@font-face{font-family:B;src:url(__BASE__fonts/bigshoulders-900.woff2) format("woff2");font-weight:900}body{margin:0;min-height:100svh;display:grid;place-items:center;background:#110c0e;color:#efe6d8;font:18px/1.6 system-ui,sans-serif;text-align:center;padding:24px}h1{font:900 5rem/.9 B,Impact,sans-serif;margin:0 0 16px}a{color:#e2c27f}</style></head><body><main><h1>JOSE<br>JORGE</h1><p>Esta página no existe. <a href="__BASE__">Ir a la web</a></p><p lang="en">This page doesn't exist. <a href="__BASE__en/">Go to the website</a></p></main></body></html>""".replace("__BASE__", urlparse(d["site_url"]).path.rstrip("/") + "/"))


def favicons():
    from PIL import Image, ImageDraw, ImageFont
    ttf = ROOT / "tools" / "node_modules" / "@expo-google-fonts" / "big-shoulders-display" / "BigShouldersDisplay_900Black.ttf"
    (OUT / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#110c0e"/><text x="32" y="45" text-anchor="middle" font-family="Big Shoulders Display,Impact,Arial Narrow,sans-serif" font-weight="900" font-size="34" fill="#e2c27f">JJ</text></svg>')
    fav_png = STATIC / "favicons"
    if not ttf.exists() and fav_png.exists():
        for f in fav_png.glob("*.png"):
            shutil.copy(f, OUT / f.name)
        return
    for size, name in [(32, "favicon-32.png"), (180, "apple-touch-icon.png"), (512, "icon-512.png")]:
        im = Image.new("RGB", (size, size), "#110c0e")
        dr = ImageDraw.Draw(im)
        font = ImageFont.truetype(str(ttf), int(size * .62)) if ttf.exists() else ImageFont.load_default()
        bb = dr.textbbox((0, 0), "JJ", font=font)
        dr.text(((size - (bb[2] - bb[0])) / 2 - bb[0], (size - (bb[3] - bb[1])) / 2 - bb[1]), "JJ", font=font, fill="#e2c27f")
        im.save(OUT / name)
        fav_png.mkdir(parents=True, exist_ok=True); im.save(fav_png / name)


def kit():
    """Kit de casting en ZIP. Fecha fija dentro del ZIP: si no cambia nada, el archivo es idéntico."""
    z = OUT / "descargas" / "kit-casting-jose-jorge.zip"

    def meter(k, nombre, datos):
        info = zipfile.ZipInfo(nombre, date_time=(2026, 1, 1, 0, 0, 0))
        info.external_attr = 0o644 << 16
        k.writestr(info, datos, compress_type=zipfile.ZIP_STORED)

    with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as k:
        for p in d["photos"]:
            f = (STATIC / "kit" if p.get("solo_kit") else OUT / "descargas") / f"jose-jorge-{p['id']}.jpg"
            meter(k, f"Jose Jorge - fotos/{f.name}", f.read_bytes())
        for L in ("es", "en"):
            meter(k, f"cv-jose-jorge-{L}.pdf", (OUT / "descargas" / f"cv-jose-jorge-{L}.pdf").read_bytes())
        meter(k, "LEEME.txt", f"Jose Jorge, actor\nRepresentante: {A['name']} · {A['email']} · {A['phone']}\nVideobook: {d['links']['videobook_youtube']}\nWeb: {d['site_url']}/\n".encode())
    print("kit", f"{z.stat().st_size/1e6:.1f} MB")


def main():
    subprocess.run([sys.executable, str(ROOT / "tools" / "images.py")], check=True)
    M = json.loads((ROOT / "docs" / "img" / "manifest.json").read_text())
    OUT.mkdir(exist_ok=True)
    if PREVIEW:
        if (OUT / "img").exists(): shutil.rmtree(OUT / "img")
        shutil.copytree(ROOT / "docs" / "img", OUT / "img")
        for f in (OUT / "img").glob("*.avif"):
            f.unlink()
        (OUT / "img" / "manifest.json").unlink(missing_ok=True)
    (OUT / "fonts").mkdir(exist_ok=True)
    for f in FONTS.glob("*.woff2"):
        shutil.copy(f, OUT / "fonts" / f.name)
    for old in ("bodoni.woff2", "hanken.woff2"):
        (OUT / "fonts" / old).unlink(missing_ok=True)
    render_pages(M)
    render_legales()
    favicons()
    if not PREVIEW:
        render_cv_og(M)
        kit()
        extras()
    print("listo:", OUT)


if __name__ == "__main__":
    main()
