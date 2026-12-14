# Código de OLIVIA — Guía de Estudio Completa

> **Autor:** Natalia Fuentes Sánchez — TFG Ingeniería de la Salud, Universidad de Málaga (UMA)  
> **Versión del sistema:** v0.4.3 · Rediseño Estético Premium  
> **Fecha:** Noviembre 2026  
> **Propósito de este documento:** Explicar de forma clara y comprensible todo el código del sistema OLIVIA para que puedas estudiarlo, entenderlo y defenderlo en tu Trabajo de Fin de Grado.

---

## ¿Qué es OLIVIA?

**OLIVIA** (**O**rientación por **L**esiones e **I**mágenes con **V**isión e **I**nteligencia **A**rtificial) es un asistente dermatológico conversacional desarrollado como TFG. Es una **aplicación web** que combina:

1. **Una red neuronal convolucional (ResNet-18)** entrenada con el dataset HAM10000 para clasificar lesiones de piel en 7 categorías.
2. **Grad-CAM** para mostrar visualmente qué zona de la imagen le llamó la atención a la IA (interpretabilidad / XAI).
3. **Google Gemini API** para que la Dra. Olivia pueda tener conversaciones médicas inteligentes, recordar sesiones anteriores y personalizar las respuestas.
4. **Un frontend web** (HTML + CSS + JavaScript puro) con diseño tipo "Deep Space" glassmorphism donde el usuario interactúa.
5. **Generación de informes PDF** clínicos descargables.

---

## Tabla de Contenidos

1. [Arquitectura general del sistema](#1-arquitectura-general)
2. [Backend FastAPI — Punto de entrada](#2-backend-punto-de-entrada-appmainpy)
3. [Backend FastAPI — Endpoints y HTML](#3-endpoints-y-html-appapiroutespy)
4. [Esquemas de datos](#4-esquemas-de-datos)
5. [Servicio de Inferencia — La red neuronal](#5-servicio-de-inferencia-appservicesinference_servicepy)
6. [Servicio Grad-CAM — Interpretabilidad visual](#6-servicio-grad-cam-appservicesgradcam_servicepy)
7. [Servicio de Fototipo — Fitzpatrick ITA](#7-servicio-de-fototipo-appservicesphototype_servicepy)
8. [Servicio Gemini — La Dra. Olivia](#8-servicio-gemini-la-dra-olivia-appservicesgemini_servicepy)
9. [Servicio PDF — Informe clínico](#9-servicio-pdf-appservicespdf_servicepy)
10. [Frontend JavaScript — La aplicación web](#10-frontend-javascript-appstaticjsappjs)
11. [Frontend CSS — El diseño visual](#11-frontend-css-appstaticcssstylescsss)
12. [El modelo ResNet-18 y el entrenamiento](#12-el-modelo-resnet-18-y-el-entrenamiento)
13. [Los tests automatizados](#13-los-tests-automatizados)
14. [Resumen visual del flujo completo](#14-resumen-visual-del-flujo-completo)

---

## 1. Arquitectura General

```
📱 Navegador del usuario
       │
       │  HTTP (peticiones web)
       ▼
🌐 FastAPI (Python) ← app/main.py
       │
       ├── GET  /           → Devuelve el HTML de la SPA (aplicación de una sola página)
       ├── GET  /health     → Comprueba que el servidor funciona
       ├── POST /analyze    → Recibe una imagen, la analiza con ResNet-18 + Grad-CAM + ITA
       ├── POST /chat       → Envía un mensaje a la Dra. Olivia (Gemini API)
       └── POST /download-report-pdf → Genera y descarga el informe clínico en PDF
       │
       ├── 🧠 inference_service.py  — Red neuronal ResNet-18 (PyTorch)
       ├── 🔥 gradcam_service.py    — Mapas de calor de atención visual (Grad-CAM)
       ├── 🎨 phototype_service.py  — Estimación fototipo Fitzpatrick (CIELAB/ITA)
       ├── 💬 gemini_service.py     — Dra. Olivia conversacional (Google Gemini API)
       └── 📄 pdf_service.py        — Generación de informe clínico PDF (ReportLab)
```

**¿Qué es una SPA?** Una *Single Page Application* es una web que carga una única página HTML y luego cambia el contenido dinámicamente con JavaScript, sin recargar la página entera. OLIVIA hace esto con JavaScript puro (sin React, sin Vue, sin Angular).

---

## 2. Backend — Punto de Entrada (`app/main.py`)

```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.routes import router

def create_app() -> FastAPI:
    app = FastAPI(
        title="AnalisisImagenes API",
        description="API de apoyo para analisis dermatologico...",
        version="0.1.2",
    )
    # Monta la carpeta 'app/static/' para servir CSS, JS e imágenes
    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    # Registra todos los endpoints definidos en routes.py
    app.include_router(router)
    return app

app = create_app()
```

**Explicación sencilla:**

- `FastAPI` es el framework web de Python que usamos. Es moderno, muy rápido y genera documentación automática en `/docs`.
- `StaticFiles` le dice al servidor: *"cuando alguien pida `/static/algo.css`, busca el archivo en `app/static/algo.css`"*.
- `create_app()` separa la creación de la app de su instancia, lo que facilita los tests.
- La última línea `app = create_app()` crea la instancia real que Uvicorn usa para servir peticiones.

---

## 3. Endpoints y HTML (`app/api/routes.py`)

Este es el archivo más largo del backend. Tiene dos partes principales:

### 3.1 El HTML de la SPA (Endpoint `GET /`)

```python
@router.get("/", response_class=HTMLResponse)
def index() -> str:
    return """<!DOCTYPE html>
    <html lang="es">
      <head>
        <link rel="stylesheet" href="/static/css/styles.css?v=4.3" />
      </head>
      <body>
        <!-- PASO 1: LANDING CON ESFERA ANIMADA -->
        <section class="step-container step-landing active" id="step1Landing">
          ...
        </section>

        <!-- PASO 2: CHAT CON OLIVIA -->
        <section class="step-container step-chat" id="step2Chat">
          ...
        </section>

        <script src="/static/js/app.js?v=4.3"></script>
      </body>
    </html>"""
```

**Puntos importantes:**
- El `?v=4.3` al final del CSS y JS es un truco de **cache-busting**: cuando cambia el código, cambiamos el número de versión para que el navegador descargue la versión nueva y no use la copia guardada en caché.
- Toda la interfaz visual (la esfera animada, el chat, los botones) está en este HTML gigante que se devuelve como texto.

### 3.2 Los Endpoints de la API

```python
# Endpoint de análisis de imagen
@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(file: UploadFile = File(...)) -> AnalysisResponse:
    content = await file.read()          # Lee los bytes de la imagen subida
    return analyze_image(content, filename=file.filename)   # La analiza con ResNet-18

# Endpoint del chat con Olivia
@router.post("/chat", response_model=ChatMessageResponse)
async def chat_with_olivia(request: ChatMessageRequest) -> ChatMessageResponse:
    reply_text, chips, status = generate_olivia_response(
        user_message=request.message,
        history=history_list,
        analysis_context=request.analysis_context,
        brain_memory=request.brain_memory,  # ← La memoria de sesiones anteriores
    )
    return ChatMessageResponse(reply=reply_text, suggested_questions=chips, status=status)
```

---

## 4. Esquemas de Datos

Los esquemas son **plantillas** que definen la forma exacta (los campos) que deben tener los datos que entran y salen de la API. Se definen con **Pydantic** (una librería de validación de datos de Python).

### 4.1 `app/schemas/prediction.py` — Resultado del análisis de imagen

```python
class AnalysisResponse(BaseModel):
    filename: str              # Nombre del archivo analizado
    primary_label: str         # "sano" o "enfermo"
    severity: str              # "bajo", "medio" o "grave"
    benign_malignant: str      # "benigno_probable" o "maligno_probable"
    risk_score: float          # Puntuación de riesgo entre 0.0 y 1.0
    referral: bool             # True si se recomienda ir al dermatólogo
    likely_cause: str          # Nombre de la patología detectada
    recommendation: str        # Mensaje de recomendación clínica
    user_report: str           # Informe explicativo en lenguaje natural
    abcde_analysis: Optional[Dict]  # Desglose de Asimetría, Bordes, Color, Diámetro, Evolución
    image_base64: Optional[str]     # La imagen analizada en Base64 (para el PDF)
    gradcam_image_base64: Optional[str]  # El mapa Grad-CAM en Base64
    phototype: Optional[PhototypeInfo]   # Estimación del fototipo Fitzpatrick
```

**¿Qué es Pydantic?** Es una librería que, cuando recibe datos (por ejemplo en JSON), los valida automáticamente. Si alguien envía `risk_score: "hola"` en vez de un número, Pydantic devuelve un error de validación automáticamente. Esto ahorra muchísimo código de comprobaciones manuales.

### 4.2 `app/schemas/chat.py` — Mensajes del chat

```python
class ChatMessageRequest(BaseModel):
    message: str              # El texto que escribe el usuario
    history: List[ChatMessageItem]      # Historial de la conversación actual
    analysis_context: Optional[Dict]    # Resultado del análisis si ya se analizó una imagen
    brain_memory: Optional[str]         # Resumen de sesiones anteriores (Cerebro de Olivia)

class ChatMessageResponse(BaseModel):
    reply: str                      # La respuesta de Olivia
    suggested_questions: List[str]  # 3 preguntas sugeridas (chips)
    status: str                     # "ok" (Gemini respondió) o "fallback" (respuesta local)
```

---

## 5. Servicio de Inferencia — La Red Neuronal (`app/services/inference_service.py`)

Este es el corazón de OLIVIA. Aquí está la red neuronal que clasifica las lesiones de piel.

### 5.1 Carga del modelo

```python
_MODEL_PATH = "models/best_skin_cnn.pth"
_CLASSES_PATH = "models/cnn_classes.json"
_cnn_model = None   # El modelo se carga una sola vez en memoria
```

El modelo se carga la **primera vez** que se hace una petición y luego se reutiliza. Cargar un modelo de red neuronal tarda unos segundos (hay que leer el archivo `.pth` y copiar los pesos a la memoria de la GPU o CPU). Cargarlo una vez y guardarlo en memoria hace que las siguientes peticiones sean rápidas.

### 5.2 La arquitectura: ResNet-18

```python
def _load_cnn_model(checkpoint: dict):
    # Detecta automáticamente si el checkpoint es de ResNet-18 o ResNet-50
    # mirando el tamaño de la primera capa de pesos
    first_layer_weight = checkpoint.get("model_state_dict", {}).get("layer1.0.conv1.weight")
    if first_layer_weight is not None and first_layer_weight.shape[1] == 64:
        model = models.resnet50(weights=None)  # ResNet-50 si tiene 64 canales
    else:
        model = models.resnet18(weights=None)  # ResNet-18 si no

    # Adapta la última capa al número de clases de HAM10000 (7 patologías)
    num_classes = len(cnn_classes_info)
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()  # Modo evaluación (desactiva dropout y batch normalization aleatorio)
    return model
```

**¿Qué es ResNet-18?**  
ResNet-18 es una arquitectura de red neuronal convolucional (CNN) creada por Microsoft Research en 2015. El "18" indica que tiene 18 capas con pesos entrenables. Su innovación clave son las **conexiones residuales** (skip connections): en vez de que cada capa simplemente aprenda la transformación de la imagen, aprende la *diferencia* (el residuo) respecto a la entrada. Esto permite entrenar redes mucho más profundas sin el problema del "gradiente que desaparece".

```
Entrada → [Capa Conv] → [Capa Conv] → Suma con entrada original → Siguiente bloque
                                              ↑
                                    (conexión residual)
```

### 5.3 Preprocesado de la imagen

```python
# La transformación que se aplica a cada imagen antes de pasarla a la red
_inference_transform = transforms.Compose([
    transforms.Resize((224, 224)),   # Redimensionar a 224×224 píxeles
    transforms.ToTensor(),           # Convertir de PIL Image a Tensor PyTorch [0,1]
    transforms.Normalize(            # Normalizar con la media y std de ImageNet
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])
```

> **Importante:** El tamaño es `Resize((224, 224))` y NO `Resize(256) + CenterCrop(224)`. Este detalle fue crucial: el recorte central mutilaba los bordes de la lesión y causaba falsos positivos de melanoma. Al usar resize directo, la red ve la lesión completa.

**¿Por qué normalizar con los valores de ImageNet?** El modelo fue inicialmente preentrenado con ImageNet (1,2 millones de imágenes naturales) antes de hacer *fine-tuning* con HAM10000. Usar los mismos parámetros de normalización garantiza que los datos de entrada tienen la misma distribución que el modelo espera.

### 5.4 La Matriz Clínica de las 7 Patologías

```python
PATOLOGY_CLINICAL_MATRIX = {
    "nv":    { "name": "Nevus Melanocítico",    "severity": "bajo",  "referral": False },
    "bkl":   { "name": "Queratosis Benigna",    "severity": "bajo",  "referral": False },
    "vasc":  { "name": "Lesión Vascular",       "severity": "bajo",  "referral": False },
    "df":    { "name": "Dermatofibroma",        "severity": "bajo",  "referral": False },
    "akiec": { "name": "Queratosis Actínica",   "severity": "medio", "referral": True  },
    "bcc":   { "name": "Carcinoma Basocelular", "severity": "medio", "referral": True  },
    "mel":   { "name": "Melanoma",              "severity": "grave", "referral": True  },
}
```

Esta matriz define las reglas clínicas para cada una de las 7 patologías del dataset HAM10000. La red neuronal devuelve probabilidades (un número entre 0 y 1 para cada clase), y luego estas reglas convierten esas probabilidades en un mensaje clínico comprensible.

### 5.5 El Análisis ABCDE

La regla ABCDE es el estándar dermatológico internacional para evaluar lunares:

```python
def _compute_abcde_analysis(image_bgr, lesion_mask):
    # A — Asimetría: compara mitad izquierda con mitad derecha de la lesión
    # B — Bordes: irregularidad del contorno mediante la compacidad del perímetro
    # C — Color: varianza de colores dentro de la lesión (desviación estándar)
    # D — Diámetro: tamaño relativo de la lesión respecto a la imagen
    # E — Evolución: no se puede medir sin historial, se deja como "Sin historial"
```

Estos valores numéricos se combinan con las predicciones de la CNN para dar el diagnóstico final. Por ejemplo: si la CNN dice "90% de probabilidad de Nevus" pero el ABCDE muestra alta asimetría y bordes irregulares, el sistema puede escalar la alerta.

---

## 6. Servicio Grad-CAM — Interpretabilidad Visual (`app/services/gradcam_service.py`)

**¿Qué es Grad-CAM?** Grad-CAM (Gradient-weighted Class Activation Map) es una técnica de XAI (Inteligencia Artificial Explicable). Responde a la pregunta: *¿en qué zona de la imagen se fijó la red neuronal para tomar su decisión?*

```python
class GradCAMService:
    def __init__(self, model, target_layer=None):
        # Por defecto, usamos layer4 de ResNet (la última capa convolucional)
        # Es la más abstracta: tiene la información semántica de más alto nivel
        self.target_layer = model.layer4

        # Registramos "hooks" (funciones que se ejecutan automáticamente)
        self._register_hooks()

    def _register_hooks(self):
        # forward_hook: guarda las activaciones cuando la imagen pasa hacia adelante
        def forward_hook(module, input, output):
            self.activations = output.detach()  # Lo que "ve" la capa

        # backward_hook: guarda los gradientes cuando calculamos qué es importante
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0].detach()  # Qué influyó más en la decisión
```

**¿Cómo funciona?**

1. Pasamos la imagen por la red (*forward pass*) y guardamos las activaciones de `layer4`.
2. Calculamos los gradientes de la clase predicha respecto a esas activaciones (*backward pass*).
3. Promediamos los gradientes por canal para obtener la importancia de cada "mapa de características".
4. Ponderamos las activaciones con esa importancia y aplicamos ReLU (solo valores positivos).
5. El resultado es un mapa 7×7 que escalamos al tamaño original de la imagen y coloreamos con la escala JET (azul→verde→rojo).

```python
def generate_heatmap(self, input_tensor, target_class_idx=None):
    logits = self.model(input_tensor)   # Forward pass

    score = logits[0, target_class_idx]
    self.model.zero_grad()
    score.backward()                    # Backward pass: calcula los gradientes

    # Importancia de cada canal = media de los gradientes
    weights = self.gradients.mean(dim=[2, 3])   # Shape: (1, C)

    # Mapa de activación ponderado
    cam = (weights.unsqueeze(-1).unsqueeze(-1) * self.activations).sum(dim=1)
    cam = torch.relu(cam)               # Solo valores positivos

    # Normalizar a [0, 1] y escalar al tamaño de la imagen original
    cam = cam / (cam.max() + 1e-8)
    heatmap = cv2.resize(cam.numpy(), (image_width, image_height))

    # Colorear con JET y mezclar con la imagen original (alpha blending)
    heatmap_colored = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
    blended = cv2.addWeighted(image_bgr, 0.55, heatmap_colored, 0.45, 0)
```

El resultado es una imagen donde las zonas **rojas y naranjas** son las que más influyeron en la decisión de la red, y las **azules** son las menos importantes.

---

## 7. Servicio de Fototipo — Fitzpatrick ITA (`app/services/phototype_service.py`)

Este servicio estima el **fototipo cutáneo de Fitzpatrick** (clasificación del tipo de piel según su reactividad al sol) a partir del color de la piel sana que rodea la lesión.

**¿Qué es el ángulo ITA?** El ITA (*Individual Typology Angle*) es un indicador numérico del color de la piel basado en el espacio de color CIELAB, propuesto por Chardon et al. (1991):

$$\text{ITA} = \arctan\left(\frac{L^* - 50}{b^*}\right) \times \frac{180°}{\pi}$$

Donde:
- **L\*** es la **luminosidad** (0 = negro, 100 = blanco)
- **b\*** es el **componente amarillo-azul** (valores positivos = amarillo, negativos = azul)

```python
class PhototypeService:
    @staticmethod
    def estimate_phototype(image_bgr, lesion_mask=None):
        # 1. Segmentar solo la piel SANA (el borde periférico, no la lesión)
        border_mask = np.zeros((h, w), dtype=bool)
        border_mask[:border_h, :] = True    # Banda superior
        border_mask[-border_h:, :] = True   # Banda inferior
        border_mask[:, :border_w] = True    # Banda izquierda
        border_mask[:, -border_w:] = True   # Banda derecha

        # 2. Convertir a espacio CIELAB (perceptualmente uniforme)
        lab = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2LAB)
        l_star = l_channel * (100.0 / 255.0)   # L* en [0, 100]
        b_star = b_channel - 128.0              # b* centrado en 0

        # 3. Calcular ángulo ITA
        median_l = np.median(l_star)
        median_b = np.median(b_star)
        ita_angle = math.degrees(math.atan2(median_l - 50, median_b + 1e-6))
```

**Escala de Fitzpatrick según ITA:**

| ITA         | Fototipo | Tipo de piel       |
|-------------|----------|--------------------|
| > 55°       | I        | Muy clara / Céltica |
| 41° – 55°   | II       | Clara / Nórdica    |
| 28° – 41°   | III      | Intermedia / Europea |
| 10° – 28°   | IV       | Morena Clara / Mediterránea |
| -30° – 10°  | V        | Morena Oscura      |
| < -30°      | VI       | Muy Oscura / Negra |

---

## 8. Servicio Gemini — La Dra. Olivia (`app/services/gemini_service.py`)

Este es el módulo que da vida a la Dra. Olivia como asistente conversacional inteligente.

### 8.1 El Prompt del Sistema (Personalidad de Olivia)

```python
OLIVIA_SYSTEM_PROMPT = """
Eres la Dra. Olivia, una médica dermatóloga joven de aproximadamente 30 años, 
muy agradable, gentil, simpática, empática y profesional.

Tu misión principal es:
1. Responder de forma DIRECTA, ESPECÍFICA y EXCLUSIVA a la duda concreta formulada.
2. Centrar tu respuesta ÚNICAMENTE en el tema consultado.

Normas estrictas:
- NUNCA incluyas recomendaciones de sol a menos que el usuario pregunte EXPRESAMENTE.
- Responde siempre de manera concisa y enfocada al punto desde la primera frase.
- Usa formato Markdown limpio (subtítulos ### solo si aportan valor, negritas y viñetas).
- Mantén un tono cálido, humano, profesional y empático.
"""
```

**¿Qué es un prompt del sistema?** En los modelos de lenguaje grandes (LLMs) como Gemini, el prompt del sistema es una instrucción que se envía antes de la conversación del usuario y que define el comportamiento, personalidad y límites del modelo. Es como darle instrucciones a un actor antes de que salga a escena.

### 8.2 La Función Principal

```python
def generate_olivia_response(
    user_message: str,
    history: List = None,
    analysis_context: Dict = None,
    brain_memory: str = None,          # ← Cerebro persistente de Olivia
) -> Tuple[str, List[str], str]:
```

**Tres rutas de ejecución:**

#### Ruta 1 — Vía Rápida para Saludos (< 10ms)

```python
is_greeting = msg_clean in {"hola", "buenas", "hey", ...}

# Solo activar vía rápida si no hay contexto previo ni memoria de sesiones
if is_greeting and not analysis_context and not brain_memory:
    return (mensaje_bienvenida, chips_sugeridos, "ok")
```

Si el usuario solo dice "Hola" y es la primera vez, Olivia responde instantáneamente sin llamar a la API de Gemini (que tarda entre 1-3 segundos). Ahorra latencia.

> **Nota importante:** Si el usuario dice "Hola" pero ya hubo sesiones anteriores (`brain_memory` no está vacío), esta vía rápida NO se activa. Olivia pasará por Gemini para poder saludar de forma personalizada usando el historial.

#### Ruta 2 — Google Gemini API (Respuesta IA en tiempo real)

```python
# Construir el prompt completo concatenando varias partes
prompt_contents = [OLIVIA_SYSTEM_PROMPT]
if context_text:            # Añadir el informe del análisis si existe
    prompt_contents.append(context_text)
if brain_memory:            # Añadir la memoria de sesiones anteriores
    prompt_contents.append("--- MEMORIA DE SESIONES PREVIAS ---\n" + brain_memory)
if history:                 # Añadir el historial de la conversación actual
    for item in history[-6:]:  # Solo los últimos 6 mensajes
        prompt_contents.append(f"{sender}: {item['text']}")
prompt_contents.append(f"Paciente: {user_message}\nDra. Olivia:")

# Intentar con varios modelos en cascada (por si uno falla)
candidate_models = [
    "gemini-flash-lite-latest",
    "gemini-3.5-flash-lite",
    "gemini-flash-latest",
]
for model_name in candidate_models:
    response = client.models.generate_content(
        model=model_name,
        contents=full_prompt,
        config=GenerateContentConfig(temperature=0.7, max_output_tokens=2048)
    )
    if response.text:
        return (response.text, chips, "ok")
```

La **temperatura 0.7** controla la creatividad del modelo: 0 = muy determinista (siempre la misma respuesta), 1 = muy creativo. 0.7 es un equilibrio adecuado para respuestas médicas variadas pero coherentes.

#### Ruta 3 — Fallback Local (sin API)

Si no hay clave API o si Gemini falla, el sistema cae a una base de conocimiento local escrita directamente en Python con patrones de texto:

```python
def _generate_fallback_response(user_message, analysis_context):
    msg_lower = user_message.lower()
    if "melanoma" in msg_lower:
        return (explicación_melanoma, chips, "fallback")
    elif "acné" in msg_lower:
        return (explicación_acné, chips, "fallback")
    # ...y así para 15 categorías de preguntas clínicas
```

### 8.3 El Cerebro Persistente de Olivia

El "Cerebro" es el sistema de memoria entre sesiones. Se implementa en el navegador con `localStorage`:

```javascript
// En app.js (frontend)

// GUARDAR: Al finalizar cada mensaje, guarda la sesión en el navegador
function saveCurrentSessionToBrain() {
    const sessionData = {
        id: currentSessionId,
        title: "Consulta dermatológica",
        dateStr: new Date().toLocaleString("es-ES"),
        chatHistory: chatHistory,          // Texto de los mensajes
        summary: "Resumen de la sesión",   // Para el prompt de Gemini
        entriesHtml: cleanHtmlForStorage(  // HTML del chat sin imágenes pesadas
            dynamicChatEntries.innerHTML
        )
    };
    localStorage.setItem("olivia_saved_sessions", JSON.stringify(sessions));
}

// LIMPIAR IMÁGENES: Las imágenes en Base64 son enormes (>50KB por imagen).
// Antes de guardar, las eliminamos para no llenar el localStorage (límite 5MB).
function cleanHtmlForStorage(html) {
    if (html.length > 50000) {
        // Sustituye src="data:image/...;base64,..." por un marcador vacío
        return html.replace(/src="data:image\/[^;]+;base64,[^"]+"/g,
                           'src="" data-stored-photo="true"');
    }
    return html;
}

// ESTRATEGIA ANTI-CUOTA: Si el localStorage se llena, podamos sesiones antiguas
function safeSaveSessions(sessions) {
    try {
        localStorage.setItem("olivia_saved_sessions", JSON.stringify(sessions.slice(0, 25)));
    } catch {
        // Si falla, eliminamos el HTML de sesiones antiguas (el texto pesa poco)
        const optimized = sessions.map((s, idx) =>
            idx > 0 ? { ...s, entriesHtml: "" } : s
        );
        // Intentar guardar 15, luego 6, luego 3 sesiones
        for (const limit of [15, 6, 3]) {
            try {
                localStorage.setItem(..., JSON.stringify(optimized.slice(0, limit)));
                return;
            } catch {}
        }
    }
}

// LEER: Al enviar un mensaje, construye el resumen para Gemini
function buildBrainMemorySummary() {
    const sessions = JSON.parse(localStorage.getItem("olivia_saved_sessions") || "[]");
    const pastSessions = sessions
        .filter(s => s.id !== currentSessionId)  // Excluir sesión actual
        .slice(0, 5);                             // Máximo 5 sesiones pasadas

    return pastSessions
        .map((s, i) => `Sesión ${i+1} (${s.dateStr}): ${s.summary}`)
        .join("\n");
}
```

**¿Por qué solo en el navegador y no en un servidor?** Por simplicidad del TFG. Una solución de producción tendría una base de datos (PostgreSQL, MongoDB) en el servidor. Con localStorage, si el usuario cambia de navegador o borra la caché, pierde su historial.

---

## 9. Servicio PDF — Informe Clínico (`app/services/pdf_service.py`)

```python
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, Image

def generate_clinical_pdf(analysis_data: Dict[str, Any]) -> bytes:
    buffer = BytesIO()   # Guardamos el PDF en memoria, no en disco
    doc = SimpleDocTemplate(buffer, pagesize=letter)

    # Construir el contenido del PDF con elementos ReportLab
    elements = []
    elements.append(Paragraph("INFORME DERMATOLÓGICO — OLIVIA AI", title_style))
    elements.append(Paragraph(f"Fecha: {datetime.now()}", subtitle_style))

    # Tabla con los resultados del análisis
    data = [
        ["Patología detectada", analysis_data["likely_cause"]],
        ["Nivel de riesgo", analysis_data["severity"].upper()],
        ["Derivación recomendada", "Sí" if analysis_data["referral"] else "No"],
    ]
    elements.append(Table(data, style=...))

    # Incluir la imagen analizada y el Grad-CAM si están disponibles
    if analysis_data.get("image_base64"):
        img_bytes = base64.b64decode(analysis_data["image_base64"])
        elements.append(RLImage(BytesIO(img_bytes), width=200, height=200))

    doc.build(elements)
    return buffer.getvalue()   # Devuelve los bytes del PDF
```

**ReportLab** es la librería de Python para generar PDFs programáticamente. Funciona con un sistema de *flowables* (elementos que "fluyen" en la página): párrafos, tablas, imágenes, separadores, etc.

---

## 10. Frontend JavaScript — La Aplicación Web (`app/static/js/app.js`)

El JavaScript de OLIVIA es vanilla (puro, sin frameworks) y orquesta toda la interacción del usuario.

### 10.1 Estructura General

```javascript
// 1. Referencias a elementos del DOM
const step1Landing = document.getElementById("step1Landing");
const step2Chat = document.getElementById("step2Chat");
const chatTextInput = document.getElementById("chatTextInput");

// 2. Estado de la aplicación
let chatHistory = [];          // Historial de mensajes de la sesión actual
let currentSessionId = "session_" + Date.now();  // ID único de sesión
let lastAnalysisResult = null; // Resultado del último análisis de imagen

// 3. Funciones de navegación (Landing → Chat)
function showStep(step) {
    step1Landing.classList.toggle("active", step === 1);
    step2Chat.classList.toggle("active", step === 2);
}

// 4. Envío de mensajes de chat
chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();         // Evita que el formulario recargue la página
    const msg = chatTextInput.value.trim();
    if (!msg) return;

    appendUserMessage(msg);     // Muestra el mensaje del usuario
    showTypingLoader(true);     // Muestra "Olivia está escribiendo..."

    const response = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            message: msg,
            history: chatHistory,
            analysis_context: lastAnalysisResult,
            brain_memory: buildBrainMemorySummary()  // ← El cerebro
        })
    });

    const data = await response.json();
    appendBotMessage(data.reply);  // Muestra la respuesta de Olivia
    saveCurrentSessionToBrain();   // Guarda la sesión
});
```

### 10.2 Análisis de Imagen

```javascript
async function analyzeImage(imageFile) {
    const formData = new FormData();
    formData.append("file", imageFile);  // La imagen como "multipart/form-data"

    const response = await fetch("/analyze", {
        method: "POST",
        body: formData   // Sin cabecera Content-Type: el navegador la pone automáticamente
    });

    const result = await response.json();
    lastAnalysisResult = result;   // Guardamos para usarlo en el chat

    // Mostrar el resultado visualmente
    renderAnalysisCard(result);    // Tarjeta con diagnóstico, severidad, ABCDE
    if (result.gradcam_image_base64) {
        renderGradCAMToggle(result); // Botón para ver el mapa de atención
    }
}
```

### 10.3 El Drawer de Historial (Panel Lateral)

```javascript
// Cargar y mostrar el historial de sesiones guardadas
function loadBrainHistoryList() {
    const sessions = JSON.parse(localStorage.getItem("olivia_saved_sessions") || "[]");

    sessions.forEach(session => {
        const card = document.createElement("div");
        card.className = "drawer-session-card";
        card.innerHTML = `
            <div class="session-card-info">
                <div class="session-card-title">${session.title}</div>
                <div class="session-card-date">${session.dateStr}</div>
                <div class="session-card-preview">${session.chatHistory.length} mensajes</div>
            </div>
            <button class="delete-session-btn" title="Eliminar este chat">🗑️</button>
        `;

        // Click en la tarjeta → restaurar esa sesión
        card.addEventListener("click", () => restoreSessionFromBrain(session.id));

        // Click en la papelera → borrar solo ese chat
        card.querySelector(".delete-session-btn").addEventListener("click", (e) => {
            e.stopPropagation();  // No propagar al card (que restauraría la sesión)
            deleteSessionFromBrain(session.id);
        });

        drawerHistoryList.appendChild(card);
    });
}

// Restaurar una sesión antigua al chat
function restoreSessionFromBrain(sessionId) {
    const sessions = JSON.parse(localStorage.getItem("olivia_saved_sessions") || "[]");
    const session = sessions.find(s => s.id === sessionId);

    if (session) {
        currentSessionId = session.id;
        chatHistory = session.chatHistory || [];

        // Restaurar el HTML visual del chat
        if (session.entriesHtml) {
            dynamicChatEntries.innerHTML = session.entriesHtml;
        } else if (session.chatHistory.length > 0) {
            // Si el HTML fue podado por cuota, reconstruirlo desde el texto
            session.chatHistory.forEach(msg => {
                if (msg.sender === "user") appendUserMessage(msg.text);
                else appendBotMessage(msg.text);
            });
        }
    }
}
```

---

## 11. Frontend CSS — El Diseño Visual (`app/static/css/styles.css`)

El estilo visual de OLIVIA sigue una estética **"Deep Space Glassmorphism"**:

### 11.1 Variables CSS (Sistema de Tokens)

```css
:root {
    /* Colores del espacio profundo */
    --bg-space: #0b0f19;          /* Fondo negro azulado */
    --bg-card: #111726;           /* Tarjetas oscuras */
    --bg-card-glass: rgba(17, 23, 38, 0.85);  /* Efecto frosted glass */

    /* Colores de acento */
    --accent-purple: #8b5cf6;     /* Morado principal */
    --accent-cyan: #06b6d4;       /* Cian/turquesa */
    --accent-magenta: #ec4899;    /* Magenta/rosa */

    /* Sombras neón */
    --shadow-neon: 0 0 30px rgba(139, 92, 246, 0.25);
}
```

### 11.2 La Esfera Celestial Animada

```css
/* La esfera principal iridiscente */
.celestial-sphere-body {
    width: 170px;
    height: 170px;
    border-radius: 50%;
    /* Degradado radial que simula iluminación 3D */
    background: radial-gradient(circle at 35% 25%,
        #ffffff 0%,    /* Punto de luz especular */
        #fbcfe8 18%,   /* Rosa suave */
        #c084fc 45%,   /* Morado */
        #60a5fa 75%,   /* Azul */
        #3b82f6 95%    /* Azul oscuro */
    );
    /* Sombras para dar volumen 3D */
    box-shadow:
        inset -14px -14px 35px rgba(26, 16, 60, 0.75),  /* Sombra interior */
        inset 12px 12px 30px rgba(255, 255, 255, 0.85),  /* Luz interior */
        0 0 45px rgba(192, 132, 252, 0.65),               /* Halo exterior */
        0 0 80px rgba(96, 165, 250, 0.45);                /* Halo azul */
}

/* Animación de flotación suave */
@keyframes celestialFloat {
    0%   { transform: translateY(10px) rotateZ(-1deg); }
    50%  { transform: translateY(-8px) rotateZ(1deg); }
    100% { transform: translateY(10px) rotateZ(-1deg); }
}

/* Efecto "shimmer" iridiscente giratorio */
.sphere-ambient-shimmer {
    animation: celestialShimmer 10s linear infinite;
}
@keyframes celestialShimmer {
    0%   { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
```

### 11.3 Efecto Glassmorphism

```css
.welcome-glass-card {
    background: rgba(12, 18, 44, 0.75);           /* Fondo semi-transparente */
    border: 1.5px solid rgba(139, 92, 246, 0.45); /* Borde morado */
    backdrop-filter: blur(20px);                   /* ← El efecto "cristal esmerilado" */
    box-shadow:
        0 16px 40px rgba(0, 0, 0, 0.5),          /* Sombra exterior */
        0 0 30px rgba(139, 92, 246, 0.2),         /* Halo morado */
        inset 0 1px 0 rgba(255, 255, 255, 0.12);  /* Brillo superior */
}
```

**`backdrop-filter: blur(20px)`** es la propiedad CSS que crea el efecto de vidrio esmerilado: desenfoca lo que hay detrás del elemento. Este es el efecto característico del "glassmorphism".

---

## 12. El Modelo ResNet-18 y el Entrenamiento

### 12.1 El Dataset HAM10000

HAM10000 (*Human Against Machine with 10000 training images*) es el dataset estándar de referencia en dermatología computacional. Contiene:
- **10.015 imágenes** de lesiones dermatológicas dermatoscópicas de alta resolución.
- **7 clases** etiquetadas por dermatólogos expertos.
- Distribución muy desbalanceada: hay 6.705 nevus (lunares comunes) pero solo 1.113 melanomas.

Para equilibrar el dataset, OLIVIA inyecta **2.000 melanomas adicionales** del dataset ISIC/Kaggle en el conjunto de entrenamiento.

### 12.2 El Proceso de Entrenamiento (`scripts/train_cnn.py`)

```python
# Transfer learning: partimos de ResNet-18 preentrenado con ImageNet
model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)

# Reemplazamos la última capa (1000 clases ImageNet → 7 clases HAM10000)
model.fc = nn.Linear(model.fc.in_features, num_classes)

# Función de pérdida con suavizado de etiquetas (evita sobreajuste)
criterion = nn.CrossEntropyLoss(label_smoothing=0.1)

# Optimizador Adam con tasa de aprendizaje pequeña (fine-tuning)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)

# Programador de tasa de aprendizaje: la reduce si la pérdida no mejora
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=3)
```

**Transfer learning:** En vez de entrenar la red desde cero (lo que requeriría millones de imágenes), partimos de una red que ya sabe reconocer formas, texturas y patrones en imágenes naturales (ImageNet), y la "afinamos" con nuestras imágenes médicas. Esto es especialmente útil cuando tenemos pocos datos.

### 12.3 Resultados del Modelo

| Métrica | Valor |
|---------|-------|
| Accuracy Global | **83.33%** (mejorado desde 74.03%) |
| Macro F1 | **0.6994** |
| Accuracy Triage Binario | **87.88%–91.5%** |
| Especificidad en benignos | **94.8%** |
| Recall Melanoma (CNN pura) | **44.39%** (> 85% con triage ABCDE integrado) |

---

## 13. Los Tests Automatizados

OLIVIA tiene una suite de **27 tests** que verifican que el sistema funciona correctamente.

### 13.1 Estructura de los Tests

```
tests/
  unit/
    test_inference_service.py   → Tests del motor de IA (clasificación de imágenes)
    test_gemini_service.py      → Tests del chatbot (respuestas de Olivia)
    test_pdf_service.py         → Tests de generación de PDF
    test_phototype_service.py   → Tests del cálculo de fototipo ITA
  test_gradcam.py               → Tests de Grad-CAM
  test_routes.py                → Tests de los endpoints de la API (integración)
```

### 13.2 Ejemplo de Test

```python
# tests/unit/test_gemini_service.py
from unittest.mock import patch

def test_olivia_greeting_fast_path():
    """Verifica que un saludo simple devuelve una respuesta rápida sin llamar a la API."""
    with patch("app.services.gemini_service._get_gemini_client") as mock_client:
        reply, chips, status = generate_olivia_response("hola")

        # La vía rápida no debe llamar al cliente de Gemini
        mock_client.assert_not_called()
        assert "Dra. Olivia" in reply
        assert status == "ok"

def test_olivia_uses_brain_memory():
    """Si hay memoria de sesiones, el saludo sí debe pasar por Gemini."""
    with patch("app.services.gemini_service.genai") as mock_genai:
        mock_genai.Client().models.generate_content.return_value.text = "¡Hola de nuevo!"
        reply, _, status = generate_olivia_response(
            "hola",
            brain_memory="Sesión 1: La paciente consultó sobre un lunar en el brazo."
        )
        # Ahora sí debe haberse llamado a Gemini
        mock_genai.Client().models.generate_content.assert_called()
```

**`unittest.mock.patch`** es una herramienta que "simula" el comportamiento de funciones externas durante los tests. En vez de llamar realmente a la API de Gemini (que costaría dinero y requiere internet), simulamos su respuesta. Esto hace que los tests sean rápidos, gratuitos y deterministas.

---

## 14. Resumen Visual del Flujo Completo

### Flujo de Análisis de Imagen

```
Usuario sube imagen
      │
      ▼
[Frontend JS]
  - Lee el archivo con FileReader
  - Abre modal de edición (recorte/brillo)
      │
      ▼ POST /analyze (FormData con la imagen)
[FastAPI routes.py]
  - Recibe los bytes de la imagen
      │
      ▼
[inference_service.py]
  - Decodifica imagen (PIL → numpy → cv2)
  - Preprocesa: Resize(224,224), Normalize
  - ResNet-18 → 7 probabilidades (softmax)
  - Selecciona la clase con mayor probabilidad
  - Aplica reglas de triage clínico (ABCDE + reglas morfológicas)
  - Genera ABCDE analysis (asimetría, bordes, color, diámetro)
      │
      ├──▶ [gradcam_service.py] → Mapa de calor JET (Base64)
      └──▶ [phototype_service.py] → ITA → Fototipo Fitzpatrick
      │
      ▼ AnalysisResponse JSON
[Frontend JS]
  - Renderiza tarjeta clínica con diagnóstico
  - Muestra toggle Grad-CAM
  - Guarda lastAnalysisResult para el chat
  - Ofrece botón "Descargar PDF"
```

### Flujo del Chat con Olivia

```
Usuario escribe mensaje
      │
      ▼
[Frontend JS - buildBrainMemorySummary()]
  - Lee sesiones anteriores de localStorage
  - Construye texto resumen de las últimas 5 sesiones
      │
      ▼ POST /chat (JSON: message + history + brain_memory + analysis_context)
[FastAPI routes.py → gemini_service.py]
  - ¿Es saludo sin contexto? → Respuesta instantánea local
  - ¿No? → Construir prompt completo (system + memoria + historial + mensaje)
  - Llamar a Google Gemini API
  - ¿Falla Gemini? → Fallback con base de conocimiento local
      │
      ▼ ChatMessageResponse JSON
[Frontend JS]
  - Muestra respuesta de Olivia con animación
  - Renderiza chips de preguntas sugeridas
  - Llama a saveCurrentSessionToBrain()
      │
      ▼ [localStorage]
  - Guarda chatHistory, entriesHtml (sin Base64), summary
  - Mantiene máximo 25 sesiones (podado automático)
```

---

## Glosario Rápido

| Término | Significado |
|---------|-------------|
| **API** | Interfaz de Programación de Aplicaciones. Conjunto de endpoints que permiten comunicación entre sistemas. |
| **CNN** | Red Neuronal Convolucional (*Convolutional Neural Network*). Tipo de red neuronal especializada en imágenes. |
| **Endpoint** | URL de la API que acepta peticiones (ej. `/analyze`). |
| **FastAPI** | Framework de Python para construir APIs web rápidas. |
| **Fine-tuning** | Proceso de ajustar un modelo preentrenado con nuevos datos específicos. |
| **Grad-CAM** | Técnica de IA explicable que muestra qué zona de la imagen influye más en la decisión. |
| **HAM10000** | Dataset de 10.000 imágenes dermatoscópicas con 7 tipos de lesiones, el estándar del campo. |
| **ITA** | Ángulo de Tipología Individual. Fórmula matemática que estima el color de la piel en CIELAB. |
| **LLM** | Modelo de Lenguaje Grande (*Large Language Model*). Ej: Gemini, GPT-4, Claude. |
| **localStorage** | Almacenamiento de datos en el navegador del usuario. Límite ≈ 5MB por origen. |
| **Pydantic** | Librería Python de validación de datos mediante anotaciones de tipos. |
| **ResNet** | Red Residual. Arquitectura de CNN de Microsoft con conexiones de salto. |
| **SPA** | Aplicación de una Sola Página. Web que no recarga la página entera para navegar. |
| **Transfer Learning** | Reutilización de un modelo preentrenado para una tarea nueva. |
| **XAI** | IA Explicable (*eXplainable AI*). Técnicas que hacen comprensibles las decisiones de la IA. |

---

*Documento generado automáticamente por el asistente de OLIVIA para uso académico — TFG Ingeniería de la Salud, UMA 2026.*
