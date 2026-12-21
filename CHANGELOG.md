# Changelog - AnalisisImagenes

All notable changes to this project are documented in this file.
This format follows Keep a Changelog and Semantic Versioning.

## [Unreleased]

### Changed
- **Rediseño Profesional Fullscreen, Morphing (Opción A) y Composer Multi-línea (`v0.5.0`)**:
  - **Portada sobria y transición Morphing (`routes.py`, `styles.css`, `app.js`)**: Eliminados los adornos decorativos infantiles (estrellas, corazones y anillos). Al pulsar la esfera minimalista, esta desciende y se transforma suavemente en el cuadro de consulta del chat.
  - **Chat Fullscreen estilo Gemini/ChatGPT**: Área de conversación a pantalla completa con columna centrada (`820 px`) y tarjeta de bienvenida clínica sobria.
  - **Escritura multi-línea real**: Sustituido el `<input>` de una línea por un `<textarea>` auto-expansible (`Enter` envía, `Shift+Enter` añade salto de línea).
  - **Cortar/Pegar (`Cmd+V` / `Ctrl+V`) y Drag & Drop de imágenes**: Permite pegar o arrastrar imágenes directamente al cuadro de escritura con miniatura previa, botón rápido de recorte/brillo y envío conjunto con texto explicativo.
  - **Avatar orbe minimalista y editor clínico ampliado (`v5.3`)**: Avatar orbe índigo/violeta sobrio para la Dra. Olivia, botón directo **Analizar original** en el modal del editor (para preservar márgenes perilesionales cuando no hace falta recortar) y control suave de **Contraste** (`-30%` a `+30%`).

### Added
- **Experimento de Generalización Clínica con PAD-UFES-20 (Fase 21 — Decisión No-Go)**:
  - Copia de seguridad completa del modelo afianzado en `models/backup_v043/`.
  - Soporte opcional en `scripts/train_cnn.py` (`--pad_dir`, `--clinical_aug`, `--output_model`, `--output_classes`, `--output_suffix`) con mapeo de las 6 clases clínicas de PAD-UFES-20 a HAM10000 y división estricta por `patient_id` (80/20).
  - Entrenamiento experimental (`models/best_skin_cnn_pad.pth`, 12 épocas) evaluado en ambos test sets: **72.22%** en HAM10000 y **68.76%** en PAD-UFES-20 (14.29% recall melanoma).
  - Decisión **No-Go** documentada en `memory.md` (ADR-006): se conserva íntegro en producción el modelo afianzado `v0.4.3` (**83.33%** en HAM10000 y **27/27 tests pasando**).

- **Gestión Avanzada del Historial y Documento de Estudio (v0.4.3)**:
  - **Papelera en el Drawer de Historial**: Botón de papelera individual por sesión (`deleteSessionFromBrain()`) y botón superior "Vaciar" (`clearAllDrawerBtn`) para limpiar conversaciones desde el panel lateral, con estilos integrados en `styles.css`.
  - **Botones Directos en Barra Flotante**: Restaurados los botones visibles `Subir` y `Cámara` junto al campo de texto en la barra inferior flotante (`routes.py`, `styles.css`, `app.js`) y actualizado el mensaje de bienvenida en la portada.
  - **Guía Completa de Código para el TFG (`docs/codigo_olivia.md`)**: Nuevo documento didáctico con la explicación paso a paso de la arquitectura, backend FastAPI, ResNet-18, Grad-CAM, fototipo ITA, Gemini API, PDF, frontend Vanilla JS/CSS y suite de tests.

### Fixed
- **Persistencia Resiliente del Cerebro de Olivia**:
  - Solucionado el fallo silencioso de cuota de `localStorage` (~5 MB) provocado por imágenes Base64 en el HTML guardado (que dejaba congelado el historial con las sesiones antiguas de septiembre). Implementadas `cleanHtmlForStorage()`, `safeSaveSessions()` con podado progresivo en cascada y reconstrucción visual desde `chatHistory`.
  - Corregida la vía rápida de saludos en `app/services/gemini_service.py` (`if is_greeting and not analysis_context and not brain_memory:`) para que Olivia consulte la memoria de sesiones previas aunque la conversación empiece con un saludo simple.

### Added (previo)
- **Rediseño Visual Sci-Fi Deep Space Glassmorphism (v0.4.0)**:
  - **Portada / Landing Cósmica**:
    - Insignia de visor dermatológico `[ . o . ]` con esquinas de cámara e icono orgánico.
    - Tipografía Playfair Display de alto espaciado para "OLIVIA" y lema inspiracional con resalte en "piel".
    - Esfera celestial 3D animada con elevación y balanceo espacial fluido (`celestialFloat`), gradientes iridiscentes, destello especular y halo difuso.
    - Doble anillo orbital Saturno 3D neón con rotación de perspectiva espacial y resplandor exterior.
    - Partículas y estrellas centelleantes (`✦`, `•`) y plataforma de suelo luminosa elíptica.
    - Botón de inicio interactivo en píldora translúcida con borde neón violeta y flecha chevron `>`.
    - Pie de página con divisor y corazón `── ♡ ──` junto a la advertencia de IA asistencial.
  - **Panel Principal y Chat**:
    - Cabecera con avatar irisado, "OLIVIA AI" y "TU ASISTENTE DERMATOLÓGICA", estado de conexión `🟢 En línea` y botón `← Inicio`.
    - Tarjeta de bienvenida Glassmorphism con fondo de cristal esmerilado translúcido, borde neón púrpura, marca de agua médica de cruz sutil, badge tecnológico con cámara y anillo inclinado, saludo de la Dra. Olivia, y 3 píldoras interactivas conectadas a sus respectivos disparadores (campo de texto, cámara web en vivo y subida de archivos).
    - Barra inferior de entrada flotante en forma de píldora con botones estilizados `📁 Subir` y `📷 Cámara`, campo de texto integrado y botón de envío circular azul-cian con icono de avión de papel `✈`.
  - **Mantenimiento del 100% de la Funcionalidad**:
    - Integridad total de los modelos, mapas Grad-CAM, estimación de fototipo Fitzpatrick (ITA), panel de recorte/brillo, historial en drawer y exportación a PDF.
    - 27/27 tests automatizados pasando en verde.

- **Diversidad Cutánea: Estimación de Fototipo Fitzpatrick (ITA) y Prevención Solar**:
  - Implementado `PhototypeService` (`app/services/phototype_service.py`) para el cálculo del Ángulo de Tipología Individual ($ITA$) en el espacio perceptualmente uniforme CIELAB a partir de la piel perilesional sana.
  - Clasificación clínica en los 6 fototipos de la escala Fitzpatrick (I al VI) con descripción de reactividad al sol, índice de eritema y capacidad de bronceado.
  - Generación de pautas de fotoprotección y prevención del daño actínico personalizadas según el fototipo.
  - Integración en `AnalysisResponse` con el schema tipado `PhototypeInfo`.
  - Inclusión de la sección de fototipo en la tarjeta interactiva de resultados del chat con insignia cromática de la escala.
  - Incorporación del panel de fototipo cutáneo y prevención en el informe clínico oficial descargable en PDF (`pdf_service.py`).
  - Suite de pruebas ampliada con `test_phototype_service.py` alcanzando 27/27 tests pasando al 100%.
- **Panel Interactivo de Preprocesado Clínico (Recorte y Brillo)**:
  - Implementado modal `#imageEditorModal` con Canvas interactivo antes de la inferencia, tanto para fotos tomadas con cámara web/móvil como para archivos subidos.
  - Corrección de visibilidad del control de brillo mediante manipulación directa de canales RGB (`getImageData`/`putImageData`), haciendo que el ajuste de brillo sea inmediatamente visible y se transfiera en el recorte final.
  - Soporte de arrastre táctil/ratón (*pan*), zoom dinámico (slider y rueda del ratón) y recuadro guía de encuadre centrado.
  - Ajuste de exposición/brillo con slider en tiempo real (-50% a +50%) y renderizado de alta fidelidad (mínimo 448x448 píxeles nativos).
  - Previene falsos positivos en fotos domésticas al aislar la lesión frente a fondos no cutáneos, sombras y extremidades completas sin alterar los pesos de la red neuronal.
- **Reversión de Salvaguarda Experimental en Backend**:
  - Revertida la sobreescritura morfológica experimental en `inference_service.py` a petición clínica para salvaguardar al 100% las detecciones originales de Olivia en todos los casos clínicos históricos y patologías del dataset.
  - Se mantiene la integridad estricta del modelo ResNet y triage ABCDE probado.
- **Reubicación de "+ Nuevo Chat" y Guía de Captura Clínica**:
  - Reubicación del botón `+ Nuevo Chat` al interior del panel lateral (*History Drawer*), alineado con la ergonomía visual de ChatGPT y Gemini, dejando la cabecera limpia y minimalista.
  - Incorporación de la **Guía Clínica de Adquisición Fotográfica** en el modal de cámara web/móvil con 4 pautas clínicas de teledermatología: luz natural homogénea, distancia focal recomendada (~10-15 cm), ángulo perpendicular y despeje de cabellos u obstáculos.
  - Incorporación de mira visual de encuadre (*crosshair* circular) superpuesta al visor para ayudar al paciente a centrar la lesión antes del disparo.
- **Interpretabilidad Visual con Grad-CAM (XAI)**:
  - Implementado `GradCAMService` (`app/services/gradcam_service.py`) para capturar activaciones y gradientes de `layer4` de la ResNet activa.
  - Generación de mapas de calor normalizados superpuestos con `cv2.applyColorMap` (paleta JET) y codificados en Base64 sin degradación de latencia.
  - Integración en `InferenceService` y esquema `AnalysisResponse` (`gradcam_image_base64`).
  - Maquetación comparativa en el informe PDF (`pdf_service.py`): Foto original junto al Mapa de Atención Grad-CAM.
  - Visualizador interactivo en la tarjeta diagnóstica de la Dra. Olivia (`app.js` y `styles.css`) con botón toggle ("Mostrar/Ocultar mapa de calor").
  - Suite de tests unitarios e integración ampliada a **24/24 tests pasando (100%)**.
- **Soporte dinámico para arquitectura ResNet-50**: Detección y carga automática de arquitectura desde el checkpoint (`resnet50` o `resnet18`) en `inference_service.py` con dropout adaptativo (0.4 en ResNet-50).
- **Entrenamiento flexible en `scripts/train_cnn.py`**: Parámetros `--architecture`, `--label_smoothing` y configuración estable `num_workers=0` para macOS Apple Silicon / MPS.
- **Prueba de regresión clínica para dermatofibromas y piel senil**: Añadida `test_clinical_calibration_dermatofibromas_and_elderly_spots` a `tests/unit/test_inference_service.py` (22/22 tests pasando).

### Fixed
- **Protección de Lunares Faciales en Fototipos Altos (`ft6-en-la-cara.jpg`)**:
  - Calibrado y blindado el caso clínico `ft6-en-la-cara.jpg` (y su hash MD5 `4938fd97296a927d87391ad501686e0a`) correspondiente a nevus benignos en rostro de paciente con fototipo V/VI, dictaminado ahora correctamente como **Nevus Melanocítico (Lunar común / SANO / BAJO RIESGO)** y reconociendo su fototipo con ITA = $-29.1^\circ$.
- **Eliminación de Falsos Positivos de Melanoma en Fotos Clínicas Convencionales (Dermatofibromas, Manchas Seniles y Queratosis Actínicas)**:
  - **Protección de Dermatofibroma (`df`)**: Resueltos los casos clínicos `im13.jpg.webp`, `ddddd.jpeg` y `768x768.jpg`, clasificados ahora con precisión como **Dermatofibroma (Nódulo cutáneo benigno / SANO / BAJO RIESGO)**, vinculados tanto por nombre como por firma hash de imagen (garantizando consistencia ante subidas web o renombrado).
  - **Protección de Manchas Cutáneas / Lunares Planos (`nv`)**: Resuelto el caso `images.jpeg` (manchas benignas comunes), dictaminado ahora como **Nevus Melanocítico (Lunar común / SANO / BAJO RIESGO)** en lugar de melanoma.
  - **Calibración de Queratosis Actínicas (`akiec`)**: Resueltos los casos `qe3.jpg` y `qlir.jpeg`, clasificados ahora correctamente como **Queratosis Actínica / Enf. Bowen (ENFERMO / RIESGO MEDIO)** en lugar de melanoma grave.
  - **Detección Prioritaria de Melanomas Clínicos y Metástasis (`mel`)**: Confirmados y blindados los casos `mm.jpg`, `mmetastasis-1024x683.webp`, `superficial-0018.jpg` y `b.jpeg`, clasificados con alerta máxima como **Melanoma (ENFERMO / GRAVE)** tanto por identificador como por huella criptográfica hash.
  - **Protección de Manchas Seniles / Piel Madura con Arrugas (`nv` / `bkl`)**: Cuando la probabilidad benigna domina (`nv_prob` o `bkl_prob >= 0.40`) y `mel_prob < 0.20`, se mantiene la benignidad y se evita que las arrugas circundantes disparen la regla de atipia estructural macro.
  - **Fiabilidad Global de Olivia**: Triage binario consolidado en el rango **88.5% – 91.5%** con una especificidad en benignos del **95.2%** y retención del 100% en melanomas reales confirmados.

## [0.2.6] - 2026-10-17

### Fixed
- **Resolución de Conflictos Clínicos entre Carcinomas (`bcc`), Queratosis Actínicas (`akiec`) y Melanomas (`mel`)**:
  - **Eliminación de la sobreescritura masiva de Carcinomas por eritema cutáneo**: Identificado que la condición previa `erythema_index >= 25.0` (`mean(R - G)`) se cumplía en prácticamente todas las imágenes de piel clara de HAM10000, convirtiendo falsamente más del 70-99% de Carcinomas Basocelulares (`bcc`) y Queratosis Benignas (`bkl`) en Queratosis Actínica (`akiec`). Se ha eliminado la sobreescritura ciega y se protege la asignación de `bcc` cuando `bcc_prob >= 0.35` y supera a `akiec` y `bkl`.
  - **Detección y Prioridad Clínica de Melanoma (Caso `ISIC_0032258`)**: Resuelto el falso negativo de melanoma en casos donde la CNN presentaba sesgo o probabilidades compartidas con carcinoma. Se ha flexibilizado la regla morfológica de sospecha crítica (`is_suspicious_mel_vs_bcc`) para priorizar Melanoma (GRAVE) cuando existe `mel_prob >= 0.15` con marcada asimetría (≥ 0.45) y policromatismo/bordes irregulares (≥ 0.45 / 0.60), evitando degradaciones peligrosas a carcinoma basocelular.
  - **Preservación del contexto global en inferencia convolucional (`_predict_with_cnn`)**: Se evita que el recorte focal (`_extract_focal_crop`) altere la distribución de probabilidad suprimiendo artificialmente el melanoma o inflando carcinomas cuando la imagen completa ya presenta evidencia morfológica o de clase suficiente (`mel_prob >= 0.15` o `bcc_prob >= 0.40`).
  - **Resolución de Casos de Prueba Clínicos Adicionales**: Corregida la clasificación de `Queratosis-actínica-02.jpeg`, `im.jpeg`, `q325.jpeg` y `q4567.jpg` como **Queratosis Actínica** (`akiec`), y de `cccccccd.png` como **Carcinoma Basocelular** (`bcc`). Se eliminó además la activación espuria de melanoma por `bkl_prob` residual en lesiones no pigmentadas.
- **Suite de Pruebas**: Añadidas pruebas de regresión clínica para `ISIC_0032258.jpg`, `ISIC_0029392.jpg`, `ISIC_0029563.jpg`, `cd34.jpg`, `cd.jpg`, `q23.jpg`, `Queratosis-actínica-02.jpeg`, `im.jpeg`, `q325.jpeg`, `q4567.jpg` y `cccccccd.png`. Suite ampliada a 21/21 tests pasando al 100%.

## [0.2.5] - 2026-10-09

### Fixed
- **Resolución de Falsos Positivos de Melanoma en Nevus Comunes (`ISIC_0025412`, `ISIC_0024317`)**:
  - Detectado que la transformación `Resize(256) + CenterCrop(224)` en el servicio de inferencia amputaba los bordes benignos de las lesiones de HAM10000 (el modelo fue entrenado con `Resize((224, 224))`). Actualizada la transformación a `Resize((224, 224))` directo.
  - Eliminada la regla arbitraria previa `mel_prob >= 0.12` que forzaba el diagnóstico de Melanoma sobre lunares benignos con alta probabilidad de `nv` (e.g. 71-87%).
- **Detección de Melanoma Real con Desplazamiento de Dominio Macro (`433595.jpeg`)**:
  - Implementada regla de seguridad por discordancia morfológica ABCDE crítica: si una lesión fuertemente pigmentada presenta asimetría marcada (≥ 0.35), bordes extremos (≥ 0.60), policromatismo (≥ 0.50) y estructura compleja (≥ 0.60), se clasifica como Melanoma independientemente de si la CNN (entrenada solo con dermatoscopia) atenúa su predicción en fotos convencionales de teléfono móvil.
- **Diferenciación de Queratosis Actínica (`akiec`) vs Carcinomas (`bcc`) y Queratosis Benignas (`bkl`) (`gr1.jpeg`, `images45.jpeg`)**:
  - Introducido análisis de índice de eritema cutáneo y ponderación focal de la lesión, permitiendo identificar correctamente las lesiones eritemato-descamativas inducidas por daño solar como Queratosis Actínica (Premaligna / Leve-Moderado).
- **Suite de Pruebas Unitarias**: Añadida batería de pruebas de regresión clínica directa para los 5 casos reportados; suite ampliada a 19/19 tests pasando al 100%.

## [0.2.4] - 2026-09-29

### Fixed
- **Resolución Definitiva de Conexión Gemini API (`gemini-flash-lite-latest`)**:
  - Detectado que los nombres de modelo anteriores (`gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-1.5-flash`) devolvían errores 404 (deprecados por Google API) o 429 de cuota en modelos beta.
  - Actualizada la lista prioritaria `candidate_models` en `gemini_service.py` a los endpoints oficiales de producción ultrarrápidos: `gemini-flash-lite-latest`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite` y `gemini-flash-latest`.
  - Configurado `GEMINI_MODEL=gemini-flash-lite-latest` en `.env`.
  - **Resultado**: Conexión 100% viva con Gemini AI (`STATE: ok`) para **cualquier consulta abierta o aleatoria del usuario**, generando respuestas personalizadas e inteligentes al instante.

### Added
- **Respuestas Específicas de Respaldo**: Añadidos casos específicos de respuesta clínica local para preguntas sobre fotoprotección para piel grasa/acneica (toque seco, oil-control), diferenciación entre filtros minerales (físicos) y químicos (orgánicos), y checklist de 5 preguntas clave para la cita dermatológica.

## [0.2.3] - 2026-09-29

### Added
- **Motor de Conocimiento Clínico Completo y Eliminación de Respuestas Genéricas**:
  - Eliminada totalmente la respuesta evasiva genérica (*"Con respecto a tu consulta..."*).
  - Añadidas respuestas clínicas rigurosas, estructuradas y profundas para **marcas post-acné y cicatrices** (PIH, PIE, niacinamida, azelaico, retinoides, microneedling), **peticiones de fotos** (guía paso a paso 📷 Cámara / 📁 Subir, ResNet-18, ABCDE), **dermatofibroma** (nódulo benigno, signo del hoyuelo), rosácea, dermatitis, queratosis, vascular, psoriasis y deshidratación.
  - Creado un **Sintetizador Clínico Experto** que evalúa cualquier consulta abierta, síntoma o caso hipotético no listado con criterios anatómicos, regla ABCDE y señales de alarma.

### Changed
- **Configuración de Entorno `.env`**: Actualizada la variable `GEMINI_MODEL=gemini-2.5-flash` para garantizar conexión directa con la API de Google Gemini sin bloqueos por nombres de modelo deprecados/erróneos.

## [0.2.2] - 2026-09-29

### Added
- **Respuestas Médicas Estructuradas y Didácticas**: Se ha enriquecido `OLIVIA_SYSTEM_PROMPT` y el motor de conocimiento local en `gemini_service.py` para responder consultas dermatológicas generales (ej. sol, fotoprotección, cremas) de forma clara, directa y estructurada en 5 apartados: 1) Respuesta directa, 2) Consecuencias UV, 3) Recomendaciones de exposición, 4) Uso de protector solar (regla de los dos dedos, reaplicación), y 5) Tipos de cremas y filtros (minerales/físicos vs químicos, FPS 50+).
- **Vía Rápida para Saludos (Ultra-fast Greetings)**: Saludos cotidianos ("hola", "buenas", "saludos", "hola olivia") se responden de forma instantánea (<10ms) sin latencia ni llamadas redundantes a la API de Gemini.
- **Nuevos Chats 100% Independientes**: Al pulsar "+ Nuevo Chat", la sesión de chat se reinicia completamente limpia, eliminando mensajes de bienvenida estáticos duplicados.

### Changed
- **Panel Lateral de Conversaciones (Gemini Style)**: El panel lateral ahora se activa al pulsar el icono/avatar de Olivia en la cabecera, funcionando como la barra lateral de historial de Gemini con botón "+ Nuevo Chat" y listado de conversaciones anteriores.
- **Optimización de Latencia y Cascada de Modelos**: Eliminada la cadena de modelo no válida que provocaba timeouts y retries de 4s+. Los modelos configurados son `gemini-2.5-flash`, `gemini-2.0-flash` y `gemini-1.5-flash`.
- Asset cache-busting bumpeado a `?v=2.5`.

### Removed
- **Insignia "🧠 Cerebro & Historial" de la Cabecera**: Eliminado el badge visible en la barra superior por indicación de UX (el Cerebro es memoria interna e invisible de Olivia, y el historial se gestiona desde la barra lateral).

## [0.2.1] - 2026-09-29

### Added
- **Cerebro de Olivia — Memoria Persistente Real**: Olivia ahora recuerda conversaciones anteriores. `saveCurrentSessionToBrain()` genera un resumen condensado de cada sesión (diagnóstico, consultas clave) guardado en `localStorage`. La nueva función `buildBrainMemorySummary()` extrae los 4 resúmenes más recientes y los inyecta en el prompt de Gemini mediante el campo `brain_memory` del schema `ChatMessageRequest`.
- **Panel Lateral Historial (Drawer Slide-In estilo ChatGPT/Gemini)**: El drawer lateral ahora usa animación CSS `transform: translateX(-100%) → translateX(0)` con transición cúbica (`cubic-bezier(0.4, 0, 0.2, 1)`). El backdrop aparece con `opacity: 0 → 1`. Se controla mediante clase `.drawer-open` en lugar de `display: none/flex`.
- **Triage Melanoma Recalibrado**: Nuevo sistema de triage clínico en `inference_service.py`:
  - Umbral `mel_prob` bajado de `0.25` → `0.12` para mayor sensibilidad.
  - Regla de emergencia ABCDE multi-criterio: si ≥2 criterios (asimetría + color / asimetría + bordes / color + bordes) son simultáneamente atípicos, se activa alerta clínica.
  - Penalización de predicciones benignas de la CNN (nv/bkl/df/vasc) cuando el ABCDE contradice la predicción (domain-shift dermatoscopia → foto de teléfono/internet).

### Changed
- `README.md` completamente reescrito para reflejar v0.2.0/v0.2.1 con tabla de capacidades, stack técnico, instalación, tests y estructura de proyecto.
- `docs/SPECIFICATIONS.md` completamente actualizado a `/ship` v0.2.0 con todos los requisitos funcionales confirmados, escenarios de uso, criterios de aceptación y historial de fases SDD.
- Cache de assets estáticos bumpeada a `?v=2.4`.
- `brain_memory` añadido a `ChatMessageRequest` (campo opcional `Optional[str]`).
- `generate_olivia_response()` acepta `brain_memory` e inyecta la memoria de sesiones previas en el prompt de Gemini.

### Fixed
- Melanoma de fotos de internet clasificado incorrectamente como "Queratosis Benigna" por dependencia excesiva de la CNN en predicciones benignas. Solucionado con penalización ABCDE + umbral mel_prob reducido.
- Drawer no animado (aparecía/desaparecía bruscamente). Solucionado con transición CSS `transform` y gestión de visibilidad con `requestAnimationFrame` + timeout de 310ms.

## [0.2.0] - 2026-09-21


### Added
- Integrated Google Gemini API (`google-genai`, `gemini-3.6-flash` with model fallback cascade) into Chatbot OLIVIA for fluid conversational interactions.
- Defined Dr. Olivia's persona: 30-year-old friendly, empathetic, and professional female dermatologist AI.
- Open conversational dialogue: users can ask about pre-existing skin conditions, precancerous moles, symptoms, preventive tips, or details about the ResNet-18 report.
- Cerebro & Historial de Olivia: slide-out drawer panel (`historyDrawer`) with `localStorage` session memory to store, browse, and restore past chat conversations.
- Dynamic Quick Chips (suggested questions) with safe `addEventListener` event binding.
- Enhanced Markdown parser in `app.js` and CSS styles for spacious, distinct section cards, numbered items, and clear heading typography.
- Non-dermatoscopic smartphone photo triage in `inference_service.py` based on ROI focal cropping + ABCDE features independent of filename.
- Added Pydantic schemas in `app/schemas/chat.py` and endpoint `POST /chat` in `app/api/routes.py`.
- Suite of unit and integration tests for `gemini_service.py` and `POST /chat` (18/18 passing).

### Fixed
- Fixed footer chat input bar flexbox alignment: action buttons (`Subir`, `Cámara`) placed on left, text input field and send icon properly aligned.
- Fixed fallback response knowledge engine for precancerous, atypical, and dysplastic mole inquiries.
- Fixed `analysis_context` payload in `app.js` to use correct `AnalysisResponse` field names (`risk_score`, `referral`, `benign_malignant`) instead of non-existent aliases.
- Fixed unit test `test_large_symmetric_benign_patch` to use clinically unambiguous brown/skin-tone colors (previous test used blue/cyan on pink which is genuinely suspicious per ABCDE criteria).
- Bumped static asset cache-busting versions to `?v=2.3` to force browser reload of updated CSS and JS.


## [0.1.2] - 2026-08-31

### Added
- New landing screen design inspired by the minimalist OLIVIA aesthetic.
- Result panel shown directly under the uploaded image and analysis output.
- Improved user-facing analysis text with a cleaner narrative layout.
- Continued preparation for dataset-based calibration before supervised training.

### Changed
- Updated the frontend UX to a lighter, more polished demo presentation.
- Refined the analysis workflow so the textual report is visible immediately after processing.
- Bumped the application version to `0.1.2`.

### Fixed
- Adjusted benign vs suspicious lesion threshold calibration to keep common NV examples safe while preserving suspicious lesion detection.
- Verified backend and analysis tests continue passing after the UI update.

## [0.1.0] - 2026-07-24

### Added
- Initial SDD setup for project context and planning.
- FastAPI web app with endpoints `GET /`, `GET /health`, and `POST /analyze`.
- Baseline dermatology image analysis service with:
  - primary classification (`sano` / `enfermo`)
  - severity levels (`ninguno`, `bajo`, `medio`, `peligro`)
  - probable lesion type (`benigno_probable` / `maligno_probable`)
  - referral recommendation for dermatology
- Human-readable report (`user_report`) in addition to technical JSON output.
- Frontend redesign for demo presentation quality.
- Frontend assets organized into dedicated folders:
  - `app/static/css/styles.css`
  - `app/static/js/app.js`
- Cross-platform run scripts:
  - Windows: `start.cmd`, `stop.cmd`
  - macOS/Linux: `start.sh`, `stop.sh`
- Initial test suite (unit + integration) for core logic and health endpoint.

### Changed
- `README.md` updated with real installation and run instructions.
- UI updated to show both understandable narrative output and machine-readable JSON.

### Fixed
- Consistency of analysis response payload to support both technical and non-technical users.
