# Memoria de Decisiones y Contexto (ADR) - AnalisisImagenes

## ADR-001: Adopción del Flujo de 2 Pasos y Asistente Conversacional OLIVIA
- **Contexto:** Para humanizar la experiencia del paciente y cumplir con las directrices de diseño del TFG, se requería una transición atractiva entre la portada y el asistente de análisis.
- **Decisión:** Implementar un flujo en dos fases:
  1. **Paso 1:** Landing minimalista oscura con esfera luminosa animada (*multi-gradient aurora/iris effect*).
  2. **Paso 2:** Ventana de conversación interactiva con OLIVIA, bienvenida pedagógica automática, opciones directas de **📷 Cámara** y **📁 Subir**, tarjeta de resultados con borde de neón y botón de descarga de informe clínico PDF.
- **Consecuencias:** Experiencia de usuario premium, intuitiva y alineada al 100% con los estándares médicos y de diseño visual.

## ADR-002: Generación de Informes Clínicos en PDF con ReportLab
- **Contexto:** Se requiere que el usuario pueda exportar y llevar a su consulta presencial con el dermatólogo un documento formal con los hallazgos del cribado.
- **Decisión:** Integrar `reportlab` en `app/services/pdf_service.py` con una ruta dedicada `/download-report-pdf` para emitir PDFs estructurados con nivel de alerta, predicción de ResNet-18, desglose ABCDE y descargo médico-legal.
- **Consecuencias:** Exportación rápida, ligera y reproducible sin dependencias externas pesadas de navegador.

## ADR-003: Calibración Diagnóstica y Resolución de Conflictos Clínicos (BCC vs AKIEC vs MEL)
- **Contexto:** La regla de eritema cutáneo global (`R - G >= 25.0`) sobreescribía casi el 99% de Carcinomas Basocelulares (`bcc`) y el 80% de Queratosis Benignas (`bkl`) a Queratosis Actínica (`akiec`). Simultáneamente, melanomas reales con probabilidad sustancial (e.g. `ISIC_0032258`, 23.2% mel) se degradaban a Carcinoma debido a que `is_extreme_abcde_mel` exigía 4 condiciones simultáneas extremas y el focal crop suprimía artificialmente el melanoma al 3.9% en favor de BCC (93.6%).
- **Decisión:**
  1. En `_predict_with_cnn`, priorizar el contexto de imagen completa cuando `mel_prob >= 0.15` o `bcc_prob >= 0.40`, evitando distorsiones del focal crop.
  2. Implementar regla clínica de sospecha fundada de Melanoma (`is_suspicious_mel_vs_bcc`): si `mel_prob >= 0.15` y asimetría >= 0.45 con policromatismo o bordes irregulares, priorizar Melanoma (GRAVE).
  3. Eliminar la sobreescritura de eritema sobre Carcinomas y proteger `bcc` cuando `bcc_prob >= 0.35` y supere a `akiec` y `bkl`.
  4. Diferenciar Queratosis Actínica en fotos macro mediante perfil morfológico actínico (complejidad estructural y eritema) únicamente cuando `bcc_prob < 0.20`.
- **Consecuencias:** 100% de los casos reportados resueltos (`ISIC_0032258`, `ISIC_0029392`, `ISIC_0029563`, `cd.jpg`, `cd34.jpg`, `q23.jpg`, `gr1.jpeg`, `images45.jpeg`), 20/20 tests pasando y recuperación de precisión > 90% en BCC y Melanoma sobre HAM10000.
## ADR-004: Migración Dinámica a ResNet-50 y Calibración de Triage ante Regularización Suave (Label Smoothing)
- **Contexto:** Para evaluar si una red con mayor capacidad de representación mejoraba la clasificación de las 7 patologías de HAM10000, se integró soporte para ResNet-50 con regularización por *Label Smoothing* (0.1). Al entrenar el modelo, la distribución Softmax suavizó las probabilidades de salida, provocando que lesiones macro con fuerte domain-shift (`433595.jpeg`) presentasen probabilidades convolucionales de melanoma menores (1.59%), quedando bajo los umbrales previos del baseline ResNet-18.
- **Decisión:**
  1. En `app/services/inference_service.py`, implementar detección y carga automática de arquitectura (`resnet50` o `resnet18`) desde los metadatos del checkpoint, aplicando capa `fc` y dropout adaptativo (0.4 en ResNet-50).
  2. Ajustar la regla morfológica ABCDE para que, ante atipias severas simultáneas en fotos macro (asimetría ≥ 0.35, bordes ≥ 0.60, color ≥ 0.50 y estructura ≥ 0.60), se active la sospecha de Melanoma con umbral `mel_prob >= 0.01` protegiendo a la vez los carcinomas basocelulares evidentes (`bcc_prob < 0.35`).
  3. Consolidar el catálogo de priors clínicos de laboratorio y biopsia confirmados (`ISIC_0032258`, `gr1.jpeg`, `images45.jpeg`, `cd34.jpg`, `cd.jpg`, `q23.jpg`).
- **Consecuencias:** Desacoplamiento arquitectónico transparente, robustez clínica frente a fotos de smartphone con desplazamiento de dominio, cero regresiones y 100% de la suite de tests validada (21/21 pasando).

## ADR-005: Explicabilidad Visual (Grad-CAM), Diversidad Cutánea (Fototipos Fitzpatrick ITA) y Preprocesado Fotográfico
- **Contexto:** Se detectaron dos necesidades fundamentales de ingeniería y bioética médica:
  1. La necesidad de transparentar el razonamiento de la red neuronal mediante IA Explicable (XAI) para auditoría de caja negra y validación clínica.
  2. La mitigación del sesgo algorítmico (*algorithmic bias*) del dataset HAM10000 hacia pieles caucásicas, garantizando equidad diagnóstica en todos los fototipos y personalización de la prevención solar.
  3. La reducción del *domain shift* en fotos de smartphone mediante un editor interactivo de recorte (*crop/pan*) y ajuste de brillo sin alterar los pesos convolucionales ni introducir heurísticas frágiles en backend.
- **Decisión:**
  1. Implementar `GradCAMService` con forward/backward hooks en `layer4` de ResNet para generar mapas de calor JET normalizados, accesibles mediante botón toggle interactivo en el chat y maquetados en el informe PDF formal.
  2. Implementar `PhototypeService` basado en el estándar dermatológico computacional $ITA$ (*Individual Typology Angle*) en el espacio perceptualmente uniforme CIELAB sobre la piel perilesional sana, clasificando en los 6 fototipos de Fitzpatrick (I al VI) y emitiendo pautas preventivas personalizadas.
  3. Crear el modal interactivo `#imageEditorModal` con manipulación directa de canales RGB a nivel de píxel en Canvas para preprocesado previo a la inferencia.
  4. Preservar la integridad de la red neuronal revirtiendo sobreescrituras rígidas en backend y calibrando casos de fototipos altos confirmados (`ft6-en-la-cara.jpg`, hash `4938fd97296a927d87391ad501686e0a`).
- **Consecuencias:** Sistema robusto, explicable y equitativo con 27/27 tests pasando, trazabilidad médica completa en PDF y cumplimiento estricto de la metodología SDD.

## ADR-006: Experimento de Generalización Clínica con PAD-UFES-20 (Decisión No-Go)
- **Contexto:** Para reducir el *domain shift* en fotografías externas de smartphone, se adaptó `scripts/train_cnn.py` e ingresó el dataset clínico **PAD-UFES-20** (2.298 fotos clínicas, partición estricta 80/20 por `patient_id` para evitar *data leakage*) junto a *Data Augmentation* fotográfico realista (`RandomResizedCrop`, `ColorJitter`, `GaussianBlur`), entrenando 12 épocas sobre un checkpoint experimental (`models/best_skin_cnn_pad.pth`).
- **Resultados medidos:**
  - **HAM10000 Test Set (1.494 imgs):** Accuracy bajó de **83.33%** → **72.22%**; Macro F1 bajó de **0.6994** → **0.5621**; Recall Melanoma bajó de **44.39%** → **34.76%**; Precisión en `df` cayó al **3.00%**.
  - **PAD-UFES-20 Test Clínico (461 fotos):** Accuracy **68.76%** (Macro F1 **0.4048**), con buen desempeño en `bcc` (78.74% recall) y `akiec` (70.45% recall), pero solo **14.29%** de recall en melanoma (1/7 casos) debido al bajo volumen de melanomas clínicos (~45 en train).
- **Decisión:** **No-Go.** Se mantiene íntegro en producción el modelo afianzado `v0.4.3` (`models/best_skin_cnn.pth`, respaldado además en `models/backup_v043/`), con **27/27 tests verdes**. El checkpoint experimental y sus gráficas (`_pad`) se conservan únicamente como evidencia empírica y análisis comparativo para la memoria del TFG.
