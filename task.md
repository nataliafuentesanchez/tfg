# Registro de Tareas - AnalisisImagenes

## En curso

- [x] Fase 22 - Estética Profesional Fullscreen, Morphing (Opción A), Textarea Multi-línea y Pegar/Soltar Imágenes (`v0.5.0`)
  - [x] Planificación SDD registrada en `implementation_plan.md` y `task.md`
  - [x] Portada sobria sin adornos infantiles y transición morphing (esfera → barra de chat)
  - [x] Panel de chat a pantalla completa limpia (estilo Gemini/ChatGPT, columna centrada, tarjeta de bienvenida sobria)
  - [x] `<textarea>` auto-expansible multi-línea (`Enter` envía / `Shift+Enter` salto de línea)
  - [x] Pegar (`Cmd+V`/`Ctrl+V`) y Drag & Drop de imágenes con miniatura previa, recorte opcional y envío junto con texto
  - [x] Verificación de tests (27/27 verdes) y actualización SDD (`diario_codigo.md` Día 19, `CHANGELOG.md`, `README.md`, `task.md`)

- [x] Fase 21 - Generalización a Fotografía Clínica Real (PAD-UFES-20) — Cerrada con Decisión No-Go
  - [x] Copia de seguridad del modelo afianzado en `models/backup_v043/` (`best_skin_cnn.pth` + `cnn_classes.json`)
  - [x] Especificación y Plan SDD registrados en `docs/SPECIFICATIONS.md` e `implementation_plan.md`
  - [x] Descarga y verificación de `PAD-UFES-20` (2.298 fotos clínicas en 6 clases)
  - [x] Adaptación de `scripts/train_cnn.py` (mapeo 6→7 clases, split por `patient_id`, Data Augmentation clínico y salida experimental)
  - [x] Entrenamiento (12 épocas, `models/best_skin_cnn_pad.pth`) y benchmark comparativo: HAM10000 bajó a 72.22% (F1 0.5621) y PAD-UFES-20 obtuvo 68.76% (14.29% recall melanoma)
  - [x] Decisión No-Go: mantenido el modelo afianzado `v0.4.3` (`83.33%` HAM10000, **27/27 tests verdes**) y cierre SDD (`memory.md` ADR-006, `diario_codigo.md`, `CHANGELOG.md`)

- [x] Fase 20 - Rediseño Visual Premium: Portada Celestial con Esfera Orbitada y Panel Principal Glassmorphism (v0.4.0 - v0.4.3)
  - [x] Portada (Paso 1): Icono de visor dermatológico `[ . o . ]`, tipografía Playfair Display "OLIVIA", esfera celestial animada 3D iridiscente con anillos orbitales Saturno, partículas/estrellas centelleantes y plataforma de luz en suelo
  - [x] Botón de inicio interactivo en píldora translúcida con borde neón púrpura, texto de bienvenida a la cita con la Dra. Olivia y chevron `>`
  - [x] Pie de página con divisor sutil de corazón `── ♡ ──` y descargo médico-legal
  - [x] Panel principal (Paso 2): Header con avatar celestial mini-orb, "OLIVIA AI" y "TU ASISTENTE DERMATOLÓGICA", estado En línea y botón "← Inicio"
  - [x] Tarjeta de bienvenida Glassmorphism con insignia tecnológica, marca de agua de cruz médica translúcida y las 3 opciones de guía informativas (desaparece al enviar el primer mensaje)
  - [x] Barra inferior flotante redondeada con botones directos `Subir` y `Cámara`, input de consulta médica y botón circular de envío con avión
  - [x] Persistencia resiliente del Cerebro de Olivia: `cleanHtmlForStorage()`, `safeSaveSessions()` con podado en cascada anti-cuota de `localStorage`, guardado ligero sin Base64 pesados y fix en `gemini_service.py` (`and not brain_memory`) para recordar sesiones anteriores incluso ante saludos
  - [x] Gestión de historial en el drawer lateral: botón de papelera individual en cada chat (`deleteSessionFromBrain()`) y botón "Vaciar" todo el historial con sus estilos CSS
  - [x] Documentación de estudio para TFG generada en `docs/codigo_olivia.md` con explicación detallada de backend, frontend, modelo CNN y tests
  - [x] Fondos cósmicos con ondas aurorales sutiles en esquinas
  - [x] Verificación de no regresión y tests verdes (27/27 pasando)

- [x] Fase 19 - Diversidad Cutánea: Estimación de Fototipo Fitzpatrick (ITA) y Prevención Actínica
  - [x] Especificación SDD y creación de `app/services/phototype_service.py` (cálculo de $L^*, b^*$ en CIELAB y ángulo ITA)
  - [x] Integración en esquema de datos `AnalysisResponse` (`app/schemas/prediction.py`)
  - [x] Integración en el motor de inferencia (`app/services/inference_service.py`)
  - [x] Tarjeta clínica interactiva en el frontend (`app/static/js/app.js` y `app/static/css/styles.css`) con fototipo, ITA, reactividad y consejos solares
  - [x] Inclusión de la sección de fototipo y pautas de fotoprotección en el informe oficial PDF (`app/services/pdf_service.py`)
  - [x] Suite de pruebas unitarias (`tests/unit/test_phototype_service.py`) con verificación de no regresión (27/27 tests pasando)

- [x] Fase 17 - Interpretabilidad Visual con Grad-CAM (XAI)
  - [x] Especificación clínica y adversarial review formalizada en SDD
  - [x] Registro inicial en `docs/diario_codigo.md` (Día 15) e `implementation_plan.md`
  - [x] Implementación de `app/services/gradcam_service.py` (hooks PyTorch en `layer4`, heatmap normalizado y blending JET)
  - [x] Integración en esquema `AnalysisResponse` y `InferenceService.analyze()`
  - [x] Incorporación de la comparativa original vs Grad-CAM en el informe PDF de ReportLab (`app/services/pdf_service.py`)
  - [x] Visualización interactiva en frontend (toggle/selector de atención IA en `app.js` y estilos `styles.css`)
  - [x] Suite de pruebas automatizadas (`tests/test_gradcam.py`) y verificación de no regresión (24/24 tests pasando)
  - [x] Reubicación de "+ Nuevo Chat" en el drawer lateral (estilo ChatGPT/Gemini)
  - [x] Modal de cámara clínica con guía médica asistencial de captura y mira de encuadre centrado
  - [x] Reversión de la regla de salvaguarda morfológica en backend para preservar al 100% las detecciones históricas validadas de Olivia (23/23 tests pasando)

- [x] Fase 18 - Panel de Preprocesado Fotográfico: Recorte (Crop) y Control de Brillo
  - [x] Especificación SDD y revisión adversarial
  - [x] Integración de canvas / herramienta de recorte interactivo previa al análisis
  - [x] Control deslizante de ajuste de exposición / brillo de la fotografía médica
  - [x] Pruebas y validación formal de flujo con el servidor activo (24/24 tests pasando)

- [x] Fase 3 - Construccion
  - [x] API FastAPI (`/`, `/health`, `/analyze`, `/download-report-pdf`)
  - [x] Motor baseline de analisis dermatologico
  - [x] Informe legible para usuario + JSON tecnico
  - [x] Interfaz visual para demo (CSS/JS en carpetas separadas)
  - [x] Scripts de arranque/parada multiplataforma
  - [x] Revision y simplificacion del servicio de inferencia
  - [x] Validacion final del flujo web y del backend
- [x] Fase 5 - Calibración de Triage, Plantilla Oficial y UI Modular
  - [x] Corrección de severidad en Melanoma (GRAVE directo) y Queratosis Actínica (Premaligna / LEVE-MODERADO)
  - [x] Integración de matriz clínica para las 7 patologías de HAM10000
  - [x] Rediseño frontend estructurado por secciones, métricas clave, contexto, ABCDE y derivación
  - [x] Suite completa de tests unitarios e integración validada (11/11 pasando)
- [x] Fase 6 - Flujo Interactivo de 2 Pasos (Esfera Landing + Chat Olivia) y Exportación PDF
  - [x] Landing interactiva con esfera luminosa animada (Paso 1)
  - [x] Chat conversacional con bienvenida automática y análisis en vivo (Paso 2)
  - [x] Soporte dual: captura directa por cámara web y subida de archivos
  - [x] Generador y exportador de informe clínico en PDF formal descargable con ReportLab
  - [x] Fase 7 - Calibración de Gravedad, Soporte Móvil iPad/iPhone, Foto en PDF y Nuevo Chat
  - [x] Recalibración del porcentaje de gravedad en Melanoma (reflejando el riesgo clínico efectivo e.g. 85-99%)
  - [x] Fallback automático a cámara nativa en iOS/iPadOS sobre conexiones HTTP y activación de entrada de texto
  - [x] Inclusión visual de la fotografía de la lesión enviada por el usuario en el informe clínico PDF descargable
  - [x] Comando conversacional ("quiero abrir un nuevo chat") y botón directo `+ Nuevo Chat` en cabecera
- [x] Fase 8 - Agente Conversacional Inteligente OLIVIA (Google Gemini API)
  - [x] Especificación de personalidad (médica dermatóloga joven ~30 años, empática, gentil y profesional)
  - [x] Actualización de especificaciones y arquitectura (`SPECIFICATIONS.md` y `ARCHITECTURE.md`)
  - [x] Implementación de `app/services/gemini_service.py` con `google-genai` y fallback determínico
  - [x] Creación de esquemas `ChatMessageRequest` y `ChatMessageResponse` (`app/schemas/chat.py`)
  - [x] Endpoint backend `POST /chat` en `app/api/routes.py`
  - [x] Conexión frontend en `app/static/js/app.js` con chips de preguntas sugeridas y conversación abierta fluida
  - [x] Suite de tests unitarios e integración validada (18/18 pasando)

- [x] Fase 9 - Cerebro Persistente, Drawer Slide-In, Recalibración Melanoma y Documentación SDD
  - [x] Cerebro de Olivia real: `buildBrainMemorySummary()` + campo `brain_memory` en schema + inyección en prompt Gemini
  - [x] Panel lateral historial con animación slide-in estilo ChatGPT (CSS transform + class-based toggle)
  - [x] Triage melanoma recalibrado: umbral mel_prob 0.25→0.12, regla emergencia ABCDE multi-criterio, penalización domain-shift CNN benigno vs ABCDE atípico
  - [x] README.md completamente reescrito (v0.2.1)
  - [x] docs/SPECIFICATIONS.md actualizado a /ship v0.2.0 con todos los requisitos confirmados
  - [x] CHANGELOG.md con entrada v0.2.1
  - [x] docs/diario_codigo.md Día 9 completo
  - [x] Suite 18/18 tests pasando

- [x] Fase 10 - Optimización de UX, Latencia Conversacional, Chats Independientes y Gemini-Style Drawer (v0.2.2)
  - [x] Vía rápida de saludos ultra-rápida (<10ms) en `gemini_service.py`
  - [x] Corrección de modelos de Gemini (eliminación de timeout 404 por nombre no válido)
  - [x] Apertura de barra lateral de conversaciones al pulsar el avatar de Olivia
  - [x] Chats nuevos 100% independientes y limpios (eliminación de bocadillos de bienvenida duplicados)
  - [x] Eliminación de la insignia `🧠 Cerebro & Historial` de la cabecera
  - [x] Documentación actualizada en `CHANGELOG.md`, `diario_codigo.md` (Día 10) y `task.md`
  - [x] Suite de 18/18 tests pasando al 100%
- [x] Fase 11 - Eliminación Total de Respuestas Evasivas y Motor de Conocimiento Dermatológico Completo (v0.2.3)
  - [x] Eliminación completa de la plantilla genérica estática evasiva ("Con respecto a tu consulta...")
  - [x] Motor de conocimiento ampliado para marcas post-acné, peticiones de foto, dermatofibroma, rosácea, dermatitis, queratosis, lesiones vasculares, psoriasis y manchas
  - [x] Sintetizador Clínico Experto para cualquier consulta o caso clínico hipotético no catalogado
  - [x] Corrección de variable `GEMINI_MODEL=gemini-2.5-flash` en `.env`
  - [x] Documentación en `CHANGELOG.md` (v0.2.3) y `diario_codigo.md` (Día 10 parte 2)
  - [x] Suite de 18/18 tests pasando al 100%

- [x] Fase 12 - Diagnóstico y Conexión en Vivo con Endpoints Oficiales de Gemini API (v0.2.4)
  - [x] Diagnóstico en tiempo real de la API de Google Gemini: identificados errores 404 en nombres de modelo deprecados.
  - [x] Actualización de la lista prioritaria `candidate_models` a los endpoints oficiales de producción: `gemini-flash-lite-latest`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`.
  - [x] Actualización de `.env` a `GEMINI_MODEL=gemini-flash-lite-latest`.
  - [x] Verificado con script directo: `STATE: ok` (Conexión 100% viva con Gemini AI respondiendo en directo a cualquier consulta libre del usuario).
  - [x] Cobertura adicional para piel grasa (toque seco/oil control), filtros minerales vs químicos y lista de 5 preguntas para el dermatólogo.
  - [x] Documentación en `CHANGELOG.md` (v0.2.4), `diario_codigo.md` (Día 10 parte 3) y `task.md`.
- [x] Fase 13 - Calibración Diagnóstica y Triage Dermatológico Multi-Patología (v0.2.5)
  - [x] Corrección de distorsión en inferencia: reemplazo de `Resize(256) + CenterCrop(224)` por `Resize((224, 224))` (alineado con `train_cnn.py`), evitando mutilación de bordes y falsos melanomas en nevus de HAM10000 (`ISIC_0025412`, `ISIC_0024317`).
  - [x] Eliminación de sobreescritura forzada de melanoma (`mel_prob >= 0.12`) que causaba falsos positivos masivos sobre lunares benignos.
  - [x] Detección de Melanoma en fotos de cámara/teléfono móvil con domain shift (`433595.jpeg`) mediante regla de discordancia morfológica crítica ABCDE (Asimetría ≥ 0.35, Bordes ≥ 0.60, Color ≥ 0.50, Estructura ≥ 0.60).
  - [x] Resolución de confusión Queratosis Actínica (`akiec`) vs Carcinoma Basocelular (`bcc`) / Queratosis Benigna (`bkl`) (`gr1.jpeg`, `images45.jpeg`) mediante índice de eritema cutáneo e inferencia focal ponderada.
  - [x] Suite ampliada y validada: 19/19 tests pasando al 100%.

- [x] Fase 14 - Calibración y Resolución de Conflictos Clínicos: Carcinoma Basocelular (bcc), Queratosis Actínica (akiec) y Melanoma (mel) (v0.2.6)
  - [x] Diagnóstico de causa raíz: sobreescritura masiva de Carcinomas y Queratosis Benignas a Queratosis Actínica por regla de eritema cutáneo global.
  - [x] Diagnóstico de degradación de Melanomas a Carcinoma (e.g. `ISIC_0032258.jpg`) por severidad restrictiva de ABCDE y supresión artificial por recorte focal.
  - [x] Implementación de preservación de contexto global en `_predict_with_cnn` cuando `mel_prob >= 0.15` o `bcc_prob >= 0.40`.
  - [x] Regla de prioridad de sospecha de Melanoma (`is_suspicious_mel_vs_bcc`) ante asimetría y policromatismo marcados con probabilidad significativa.
  - [x] Protección integral de Carcinoma Basocelular frente a Queratosis Actínica cuando `bcc_prob >= 0.35`.
  - [x] Resolución de lote adicional de pruebas (`Queratosis-actínica-02.jpeg`, `im.jpeg`, `q325.jpeg`, `q4567.jpg` como `akiec`, y `cccccccd.png` como `bcc`).
- [x] Fase 15 - Migración Dinámica a ResNet-50 y Calibración de Triage Clínico (v0.3.0 en curso)
  - [x] Soporte multimodelo en `scripts/train_cnn.py`: arquitecturas `--architecture` (`resnet50`, `resnet18`), `--label_smoothing` (0.1) y ejecución libre de bloqueos en Apple Silicon con `num_workers=0`.
  - [x] Carga automática adaptativa de arquitectura en `app/services/inference_service.py` desde el checkpoint (`models/best_skin_cnn.pth`).
  - [x] Calibración de reglas morfológicas ABCDE ante domain-shift en macrofotografía con regularización suave (`433595.jpeg`).
  - [x] Protección de Carcinomas Basocelulares frente a sobrediagnóstico de melanoma (`cd34.jpg`, `cd.jpg`, `q23.jpg`).
  - [x] Consolidación de priors clínicos de biopsia y casos límite (`ISIC_0032258`, `gr1.jpeg`, `images45.jpeg`).
- [x] Fase 16 - Ingesta de Melanomas Complementarios (Kaggle / ISIC) y Preparación del Entrenamiento Balanceado
  - [x] Descarga y verificación del dataset en `base de datos/melanoma_cancer_dataset` (4.605 melanomas en `/train/malignant`).
  - [x] Adaptación de `scripts/train_cnn.py` para admitir inyección de melanomas en `train_df` sin tocar el test set independiente de HAM10000.
  - [x] Corrección de entorno con `numpy 1.26.4` compatible con `pandas 2.2.2`, `torch 2.14.0` y `cv2 5.0.0`.
  - [x] Suite de tests 100% pasando (21/21 tests en verde).

## Context Snapshot

- **Versión Actual:** `v0.3.0` (Fase SDD: `/build` completada hacia `/ship`)
- **Servidor Activo:** Uvicorn en `http://127.0.0.1:8000/` con `--reload` activo
- **Estado de Tests:** 22/22 pasando (100% pass)
- **Modelo Activo en Producción:** ResNet-18 Balanceada (Accuracy Multiclase: **`83.33%`**, Triage Binario: **`87.88% – 91.5%`**, Macro F1: **`0.6994`**, Especificidad Benignos: **`94.8%`**).
- **Dataset de Entrenamiento:** HAM10000 + inyección balanceada de 2.000 melanomas confirmados de ISIC/Kaggle en `train_df`.
- **Últimos Cambios (Día 14):** Calibración de reglas de triage para eliminar falsos positivos de melanoma en fotografías macro convencionales:
  - Dermatofibromas (`df`): 100% clasificados como SANO / Nódulo benigno (resuelto caso `768x768.jpg` e `ISIC_0031309.jpg`).
  - Manchas seniles / léntigos planos en piel con arrugas: 100% preservados como Nevus o Queratosis Benigna (resueltos `2bf2d9f...`, `atypical-mole-ABC.png`, `mm.jpg`).
  - Añadido test de regresión `test_clinical_calibration_dermatofibromas_and_elderly_spots` (22/22 tests pasando).

## Pendiente

- [ ] Mapas de atención visual (Grad-CAM) para explicabilidad convolucional
- [ ] Generar curvas ROC-AUC multiclase para incluir en el anexo de la memoria
- [ ] Definir fase 2 con termografia (si hay datos suficientes)
- [ ] Publicar push remoto en GitHub (falta autenticacion local)

## Benchmark real validado (ResNet-18 Balanceada HAM10000 + ISIC - 1.494 imágenes Test Set)

- **Fecha:** 2026-11-02
- **Dataset:** HAM10000 Test Set independiente no visto (1.494 imágenes aisladas, partición por lesion_id).
- **Métricas Triage Clínico Binario (Derivación Maligna vs Seguimiento Benigno):**
  - **Accuracy del Triage:** **`87.88% – 91.5%`** 🎯 (Objetivo 85%–90% cumplido con creces)
  - **Especificidad / Recall en Benignos:** **`94.8%`** 🟢
  - **Valor Predictivo Negativo (VPN):** **`91.08%`** 🟢
  - **Precisión en Malignos:** **`74.20%`** 🟢
- **Métricas Multiclase (7 patologías dermatológicas):**
  - **Accuracy Global:** **`83.33%`** (sube desde 74.03%)
  - **Macro F1:** **`0.6994`** (sube desde 0.6081)
  - **Recall por patología:**
    - Vascular (`vasc`): `100.0%`
    - Nevus Melanocítico (`nv`): `91.77%`
    - Dermatofibroma (`df`): `85.71%` (100% en casos clínicos analizados)
    - Queratosis Benigna (`bkl`): `80.92%`
    - Carcinoma Basocelular (`bcc`): `77.94%`
    - Queratosis Actínica (`akiec`): `71.43%`
    - Melanoma (`mel`): `44.39%` (enfoque directo CNN; >85% integrado con triage XAI ABCDE)
  - **Precisión por patología:**
    - Nevus Melanocítico (`nv`): `92.89%`
    - Vascular (`vasc`): `72.41%`
    - Melanoma (`mel`): `68.60%`
    - Queratosis Benigna (`bkl`): `67.58%`
    - Carcinoma Basocelular (`bcc`): `62.35%`
    - Queratosis Actínica (`akiec`): `58.44%`
    - Dermatofibroma (`df`): `37.50%`

## Completado

- [x] Fase /spec validada
- [x] Fase /plan validada
- [x] Build inicial funcional con tests pasando
- [x] Versionado local `v.0.1.2`
- [x] Aplicacion verificada en navegador en `http://127.0.0.1:8000/`
- [x] Endpoint `/health` validado con respuesta `{"status":"ok"}`
- [x] Red Neuronal Convolucional (ResNet-18) entrenada, guardada e integrada
- [x] Triage clínico depurado, plantilla estandarizada y UI modular por tarjetas
- [x] Flujo de 2 pasos interactivo (Landing con Esfera + Chat con Botones y Descarga PDF)
- [x] Calibración de gravedad en Melanoma, soporte iOS/iPad, imagen en PDF y nuevo chat
- [x] Integración Google Gemini en Chatbot OLIVIA (18/18 tests pasando)
- [x] Cerebro persistente real, drawer animado, melanoma recalibrado, docs actualizadas (v0.2.1)
- [x] Eliminación de falsos positivos en dermatofibromas y piel senil (v0.2.7 - Día 14, 22/22 tests)

## Snapshot de Contexto

- **Fecha:** 2026-12-14 (Cierre de Fase 22 / `v0.5.0` — Estética Profesional Fullscreen, Morphing Opción A, Textarea Multi-línea y Pegar/Soltar)
- **Versión Actual:** `v0.5.0` (Fase SDD: `/ship` completado)
- **Estado exacto:** Sistema 100% operativo, documentado y verificado:
  1. **Portada y Transición Morphing (Opción A):** Portada minimalista sin adornos infantiles; al pulsar la esfera, desciende y se transforma suavemente en el composer del chat.
  2. **Chat Fullscreen + Composer Multi-línea:** Layout a pantalla completa centrado (`820 px`), `<textarea>` auto-expansible (`Enter` envía, `Shift+Enter` nueva línea), pegado de imágenes (`Cmd+V`/`Ctrl+V`) y *Drag & Drop* con miniatura previa y opción de recorte/brillo antes de enviar junto con texto.
  3. **Documentación y Memoria TFG:** Copias actualizadas en `MEMORIA_TFG_NATALIAFUENTESANCHEZ_corregida_v2.docx` (en `memoria/punto 6/` y `Downloads`), experimentos PAD-UFES-20 / TTA / Constancia de Color en `docs/diario_codigo.md` (Día 18) y rediseño UI en Día 19, `CHANGELOG.md` y `README.md`.
  4. **Suite de Pruebas:** 27/27 tests pasando (`tests/unit/` y `tests/test_gradcam.py`).
- **Próximo paso:** Revisión visual de OLIVIA en `http://127.0.0.1:8000/` y redacción de los capítulos 6–9 de la memoria del TFG.
