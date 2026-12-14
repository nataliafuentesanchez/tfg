# =============================================================================
# AnalisisImagenes - Proyecto para el analisis de imagenes con metodologia SDD.
# Copyright (c) 2026 Natalia Fuentes Sanchez
# Licensed under the MIT License. See LICENSE for details.
# Built with dbv-specs-ops - https://github.com/davidbuenov/dbv-specs-ops
# =============================================================================

from fastapi import APIRouter, File, HTTPException, UploadFile, Response
from fastapi.responses import HTMLResponse

from app.schemas.prediction import AnalysisResponse
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.services.inference_service import analyze_image
from app.services.pdf_service import generate_clinical_pdf
from app.services.gemini_service import generate_olivia_response

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def index() -> str:
    return """<!DOCTYPE html>
<html lang="es">
  <head>
    <title>OLIVIA AI · Orientación Dermatológica</title>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,500;0,600;1,400&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="/static/css/styles.css?v=5.1" />
  </head>
  <body>
    <div class="app-viewport">
      
      <!-- Fondos de Aurora Ambiental Sutil -->
      <div class="aurora-ambient aurora-top-left" aria-hidden="true"></div>
      <div class="aurora-ambient aurora-bottom-right" aria-hidden="true"></div>
      
      <!-- ================= PASO 1: LANDING SOBRIA CON ESFERA MORPHING ================= -->
      <section class="step-container step-landing active" id="step1Landing">
        <div class="landing-card">
          
          <div class="landing-header-minimal">
            <span class="clinical-kicker">SISTEMA DE APOYO CLÍNICO · UMA</span>
            <h1 class="brand-title">OLIVIA</h1>
            <p class="brand-tagline">Orientación dermatológica asistida por inteligencia artificial</p>
          </div>

          <!-- Esfera Luminosa Minimalista (se transforma en la barra de chat al pulsar) -->
          <div class="celestial-system-container" id="sphereTrigger" role="button" tabindex="0" title="Pulsa para iniciar la consulta">
            <div class="celestial-orb-3d-wrap" id="morphOrbWrap">
              <div class="orb-halo-ambient"></div>
              <div class="celestial-sphere-body">
                <div class="sphere-glow-inner"></div>
                <div class="sphere-specular-highlight"></div>
                <div class="sphere-ambient-shimmer"></div>
              </div>
            </div>
          </div>

          <div class="landing-actions-minimal">
            <button class="start-pill-btn" id="startConversationBtn" type="button">
              <span class="pill-text">Pulsa la esfera para iniciar la consulta</span>
              <span class="pill-chevron" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"></polyline></svg>
              </span>
            </button>
            <div class="legal-footnote">
              Herramienta académica de cribado asistido por IA · No sustituye la valoración médica presencial
            </div>
          </div>
        </div>
      </section>

      <!-- ================= PASO 2: CONVERSACIÓN FULLSCREEN, ANÁLISIS Y PDF ================= -->
      <section class="step-container step-chat" id="step2Chat">
        <div class="chat-window">
          
          <!-- Chat Header -->
          <header class="chat-header">
            <div class="chat-header-inner">
              <div class="chat-header-left" id="openHistoryDrawerBtn" title="Ver historial de conversaciones">
                <div class="header-avatar">
                  <svg class="olivia-avatar-svg" viewBox="0 0 64 64" fill="none" aria-label="Dra. Olivia">
                    <circle cx="32" cy="32" r="30" fill="#1e1b4b" stroke="#8b5cf6" stroke-width="2.2"/>
                    <circle cx="13" cy="27" r="7" fill="#312e81" stroke="#a78bfa" stroke-width="1.5"/>
                    <circle cx="51" cy="27" r="7" fill="#312e81" stroke="#a78bfa" stroke-width="1.5"/>
                    <path d="M16 28C16 17 23 11 32 11C41 11 48 17 48 28" fill="#312e81"/>
                    <circle cx="32" cy="33" r="14" fill="#fde6d8"/>
                    <path d="M18 28C21 21 27 18 32 18C37 18 43 21 46 28C41 24 36 22 32 22C28 22 23 24 18 28Z" fill="#312e81"/>
                    <circle cx="26.5" cy="33" r="4.5" stroke="#4f46e5" stroke-width="1.8" fill="rgba(255,255,255,0.28)"/>
                    <circle cx="37.5" cy="33" r="4.5" stroke="#4f46e5" stroke-width="1.8" fill="rgba(255,255,255,0.28)"/>
                    <line x1="31" y1="33" x2="33" y2="33" stroke="#4f46e5" stroke-width="1.8"/>
                    <circle cx="26.5" cy="33" r="1.4" fill="#1e1b4b"/>
                    <circle cx="37.5" cy="33" r="1.4" fill="#1e1b4b"/>
                    <path d="M27 40.5C29 43 35 43 37 40.5" stroke="#be185d" stroke-width="1.9" stroke-linecap="round"/>
                    <path d="M20 53C22 47 26 45 32 45C38 45 42 47 44 53" fill="#e2e8f0"/>
                  </svg>
                </div>
                <div class="header-meta">
                  <span class="bot-name-main">OLIVIA AI</span>
                  <span class="bot-name-sub">ORIENTACIÓN DERMATOLÓGICA</span>
                </div>
                <span class="history-hint-badge">Historial</span>
              </div>
              <div class="chat-header-right">
                <span class="status-pill"><span class="online-dot"></span> En línea</span>
                <button class="back-home-btn" id="backToLandingBtn" title="Volver al inicio">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"></line><polyline points="12 19 5 12 12 5"></polyline></svg>
                  Inicio
                </button>
              </div>
            </div>
          </header>

          <!-- Chat Messages Scroll Area -->
          <div class="chat-messages-area" id="chatMessagesArea">
            <div class="chat-messages-column">
              <!-- Contenedor dinámico para respuestas y resultados -->
              <div id="dynamicChatEntries"></div>

              <!-- Loader animado mientras analiza -->
              <div class="chat-msg-row bot-row" id="typingLoader" style="display: none;">
                <div class="msg-avatar">
                  <svg class="olivia-avatar-svg" viewBox="0 0 64 64" fill="none" aria-label="Dra. Olivia">
                    <circle cx="32" cy="32" r="30" fill="#1e1b4b" stroke="#8b5cf6" stroke-width="2.2"/>
                    <circle cx="13" cy="27" r="7" fill="#312e81" stroke="#a78bfa" stroke-width="1.5"/>
                    <circle cx="51" cy="27" r="7" fill="#312e81" stroke="#a78bfa" stroke-width="1.5"/>
                    <path d="M16 28C16 17 23 11 32 11C41 11 48 17 48 28" fill="#312e81"/>
                    <circle cx="32" cy="33" r="14" fill="#fde6d8"/>
                    <path d="M18 28C21 21 27 18 32 18C37 18 43 21 46 28C41 24 36 22 32 22C28 22 23 24 18 28Z" fill="#312e81"/>
                    <circle cx="26.5" cy="33" r="4.5" stroke="#4f46e5" stroke-width="1.8" fill="rgba(255,255,255,0.28)"/>
                    <circle cx="37.5" cy="33" r="4.5" stroke="#4f46e5" stroke-width="1.8" fill="rgba(255,255,255,0.28)"/>
                    <line x1="31" y1="33" x2="33" y2="33" stroke="#4f46e5" stroke-width="1.8"/>
                    <circle cx="26.5" cy="33" r="1.4" fill="#1e1b4b"/>
                    <circle cx="37.5" cy="33" r="1.4" fill="#1e1b4b"/>
                    <path d="M27 40.5C29 43 35 43 37 40.5" stroke="#be185d" stroke-width="1.9" stroke-linecap="round"/>
                    <path d="M20 53C22 47 26 45 32 45C38 45 42 47 44 53" fill="#e2e8f0"/>
                  </svg>
                </div>
                <div class="msg-bubble loading-bubble">
                  <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                  <span style="font-size: 0.85rem; color: #94a3b8;">La Dra. Olivia está escribiendo...</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Chat Composer Multi-línea Profesional (estilo Gemini / ChatGPT) -->
          <footer class="chat-floating-bar-wrapper">
            <div class="chat-composer-container">
              <form class="chat-composer-box" id="chatForm">
                <!-- Previsualización de imagen pegada o arrastrada -->
                <div class="pending-attachment-bar" id="pendingAttachmentBar" style="display: none;">
                  <div class="pending-thumb-wrap">
                    <img id="pendingAttachmentThumb" src="" alt="Vista previa adjunta" />
                  </div>
                  <div class="pending-attachment-meta">
                    <span class="pending-attachment-name" id="pendingAttachmentName">imagen.png</span>
                    <span class="pending-attachment-hint">Lista para analizar · Puedes añadir texto abajo antes de enviar</span>
                  </div>
                  <div class="pending-attachment-actions">
                    <button type="button" class="btn-edit-pending" id="editPendingAttachmentBtn" title="Recortar y ajustar brillo">
                      ✂️ Recortar / Brillo
                    </button>
                    <button type="button" class="btn-remove-pending" id="removePendingAttachmentBtn" title="Quitar imagen">&times;</button>
                  </div>
                </div>

                <!-- Textarea auto-expansible multi-línea -->
                <textarea
                  id="chatTextInput"
                  class="chat-textarea-field"
                  rows="1"
                  placeholder="Escribe tu consulta médica o pega una imagen (⌘V / Ctrl+V)..."
                  autocomplete="off"
                ></textarea>

                <!-- Barra inferior de herramientas del composer -->
                <div class="composer-toolbar">
                  <div class="composer-tools-left">
                    <button class="input-action-btn btn-upload-inline" id="uploadActionBtn" type="button" title="Subir imagen desde dispositivo">
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><circle cx="8.5" cy="8.5" r="1.5"></circle><polyline points="21 15 16 10 5 21"></polyline></svg>
                      <span>Subir imagen</span>
                    </button>
                    <button class="input-action-btn btn-camera-inline" id="cameraActionBtn" type="button" title="Capturar foto con cámara">
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path><circle cx="12" cy="13" r="4"></circle></svg>
                      <span>Cámara</span>
                    </button>
                    <input type="file" id="fileInputHidden" accept="image/*" style="display: none;" />
                  </div>

                  <div class="composer-tools-right">
                    <span class="composer-shortcut-hint">Shift+Enter salto · Enter enviar</span>
                    <button class="send-round-btn" id="sendTextMsgBtn" type="submit" title="Enviar mensaje">
                      <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="22" y1="2" x2="11" y2="13"></line>
                        <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                      </svg>
                    </button>
                  </div>
                </div>
              </form>
            </div>
          </footer>

        </div>
      </section>

    </div>

    <!-- Modal de Cámara Web / Móvil -->
    <div class="camera-modal" id="cameraModal" style="display: none;">
      <div class="camera-modal-backdrop" id="closeCameraBackdrop"></div>
      <div class="camera-modal-content">
        <div class="camera-modal-header">
          <div class="camera-title-row">
            <span class="camera-icon">📷</span>
            <div>
              <h3>Captura de Lesión Dermatológica</h3>
              <span class="camera-subtitle">Orientación médica de la Dra. Olivia</span>
            </div>
          </div>
          <button class="close-modal-btn" id="closeCameraBtn">&times;</button>
        </div>

        <!-- Guía de Buenas Prácticas Médicas para la Fotografía -->
        <div class="clinical-capture-tips">
          <div class="tips-header">
            <span>💡 Recomendaciones para máxima precisión:</span>
          </div>
          <div class="tips-grid">
            <div class="tip-item">
              <span class="tip-badge">1</span>
              <span><strong>Buena luz natural:</strong> Evita reflejos y sombras directas.</span>
            </div>
            <div class="tip-item">
              <span class="tip-badge">2</span>
              <span><strong>Distancia (~10-15 cm):</strong> Mantén el enfoque nítido sobre la lesión.</span>
            </div>
            <div class="tip-item">
              <span class="tip-badge">3</span>
              <span><strong>Ángulo perpendicular:</strong> Captura la lesión de frente, centrada.</span>
            </div>
            <div class="tip-item">
              <span class="tip-badge">4</span>
              <span><strong>Área despejada:</strong> Retira cabellos para no tapar los bordes.</span>
            </div>
          </div>
        </div>

        <div class="video-wrapper">
          <video id="webcamVideo" autoplay playsinline muted></video>
          <canvas id="webcamCanvas" style="display: none;"></canvas>
          <div class="camera-target-crosshair"></div>
        </div>
        <div class="camera-modal-actions">
          <button class="action-btn btn-camera snap-btn" id="snapPhotoBtn" type="button">📸 Tomar Foto</button>
        </div>
      </div>
    </div>

    <!-- ================= MODAL EDITOR: RECORTE (CROP) Y BRILLO ================= -->
    <div class="editor-modal" id="imageEditorModal" style="display: none;">
      <div class="editor-modal-backdrop" id="closeEditorBackdrop"></div>
      <div class="editor-modal-content">
        <div class="editor-modal-header">
          <div class="editor-title-row">
            <span class="editor-icon">✂️</span>
            <div>
              <h3>Ajuste Clínico de Imagen</h3>
              <span class="editor-subtitle">Encuadra la lesión y optimiza la iluminación</span>
            </div>
          </div>
          <button class="close-modal-btn" id="closeEditorBtn">&times;</button>
        </div>

        <div class="editor-workspace">
          <div class="editor-canvas-container" id="editorCanvasContainer">
            <canvas id="editorCanvas"></canvas>
            <div class="crop-overlay-guide">
              <div class="crop-box-border"></div>
              <span class="crop-hint-badge">Área focal de análisis</span>
            </div>
          </div>
        </div>

        <!-- Controles de Edición -->
        <div class="editor-controls-bar">
          <div class="control-group">
            <label for="brightnessSlider" class="control-label">
              <span>☀️ Brillo:</span>
              <span id="brightnessValueLabel" class="control-val-badge">0%</span>
            </label>
            <input type="range" id="brightnessSlider" min="-50" max="50" value="0" step="1" class="custom-slider" />
          </div>

          <div class="control-group">
            <label for="zoomSlider" class="control-label">
              <span>🔍 Zoom / Escala:</span>
              <span id="zoomValueLabel" class="control-val-badge">1.0x</span>
            </label>
            <input type="range" id="zoomSlider" min="1.0" max="3.5" value="1.0" step="0.05" class="custom-slider" />
          </div>
        </div>

        <div class="editor-help-text">
          <span>💡 Arrastra la imagen para centrar el lunar en el recuadro y usa el zoom si es necesario.</span>
        </div>

        <div class="editor-actions">
          <button class="action-btn btn-cancel-editor" id="cancelEditorBtn" type="button">🔄 Cancelar</button>
          <button class="action-btn btn-confirm-editor" id="confirmEditorBtn" type="button">
            <span>✅ Confirmar y Analizar</span>
          </button>
        </div>
      </div>
    </div>

    <!-- ================= PANEL LATERAL (HISTORIAL DE CHATS) ================= -->
    <div class="history-drawer" id="historyDrawer" style="display: none;">
      <div class="history-drawer-backdrop" id="closeDrawerBackdrop"></div>
      <div class="history-drawer-content">
        <div class="drawer-header">
          <div class="drawer-title-row">
            <div class="mini-orb"></div>
            <div>
              <h3 class="drawer-title">Conversaciones</h3>
              <span class="drawer-subtitle">Historial de chats guardados</span>
            </div>
          </div>
          <button class="close-modal-btn" id="closeDrawerBtn">&times;</button>
        </div>
        
        <div class="drawer-actions">
          <button class="action-btn btn-new-chat-drawer" id="drawerNewChatBtn" type="button">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" style="margin-right: 6px;"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
            Nuevo Chat
          </button>
          <button class="action-btn btn-home-drawer" id="drawerHomeBtn" type="button">⟵ Inicio</button>
        </div>

        <div class="drawer-section-header-row">
          <div class="drawer-section-label">📋 SESIONES ANTERIORES:</div>
          <button class="btn-clear-all-drawer" id="clearAllDrawerBtn" type="button" title="Borrar todo el historial">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
            Vaciar
          </button>
        </div>
        <div class="drawer-history-list" id="drawerHistoryList">
          <!-- Sesiones de chat cargadas dinámicamente -->
        </div>
      </div>
    </div>

    <script src="/static/js/app.js?v=5.1"></script>
  </body>
</html>
"""


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(file: UploadFile = File(...)) -> AnalysisResponse:
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="No se ha recibido contenido de imagen.")

    try:
        return analyze_image(content, filename=file.filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/download-report-pdf")
async def download_report_pdf(analysis: AnalysisResponse) -> Response:
    try:
        pdf_bytes = generate_clinical_pdf(analysis.model_dump())
        filename = f"informe_olivia_{analysis.filename.split('.')[0]}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error al generar el PDF: {exc}") from exc


@router.post("/chat", response_model=ChatMessageResponse)
async def chat_with_olivia(request: ChatMessageRequest) -> ChatMessageResponse:
    try:
        history_list = [item.model_dump() for item in request.history] if request.history else []
        reply_text, chips, status = generate_olivia_response(
            user_message=request.message,
            history=history_list,
            analysis_context=request.analysis_context,
            brain_memory=request.brain_memory,
        )
        return ChatMessageResponse(
            reply=reply_text,
            suggested_questions=chips,
            status=status
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error en el asistente conversacional: {exc}") from exc
