from flask import Flask, Response, jsonify
from flask_cors import CORS
import cv2
import time
import logging

app = Flask(__name__)
CORS(app)  # Permite requisições do Angular

# Configuração de log
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# URL do stream RTSP
RTSP_URL = 'rtsp://cury:Cury2325@streamserver.sensoreng.com.br:6554/cury/camera01'

# Cache para reutilizar a conexão
capture = None
last_frame = None
last_frame_time = 0

def get_camera_connection():
    """Obtém ou cria conexão com a câmera"""
    global capture
    
    if capture is None or not capture.isOpened():
        logger.info(f"Conectando ao stream RTSP: {RTSP_URL}")
        capture = cv2.VideoCapture(RTSP_URL)
        
        # Configurações para melhor performance
        capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        capture.set(cv2.CAP_PROP_FPS, 30)
        
        if not capture.isOpened():
            logger.error("Falha ao conectar com o stream RTSP")
            return None
    
    return capture

@app.route('/snapshot')
def snapshot():
    """Endpoint para obter snapshot da câmera"""
    global last_frame, last_frame_time
    
    try:
        cap = get_camera_connection()
        
        if cap is None:
            return jsonify({"error": "Não foi possível conectar à câmera"}), 500
        
        # Tenta capturar frame
        ret, frame = cap.read()
        
        if ret and frame is not None:
            # Atualiza o cache
            last_frame = frame
            last_frame_time = time.time()
            
            # Codifica frame como JPEG
            encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 85]
            _, buffer = cv2.imencode('.jpg', frame, encode_param)
            
            # Retorna imagem
            return Response(
                buffer.tobytes(),
                mimetype='image/jpeg',
                headers={
                    'Cache-Control': 'no-cache, no-store, must-revalidate',
                    'Pragma': 'no-cache',
                    'Expires': '0'
                }
            )
        else:
            # Se falhar, tenta usar último frame válido
            if last_frame is not None and (time.time() - last_frame_time) < 5:
                _, buffer = cv2.imencode('.jpg', last_frame)
                return Response(buffer.tobytes(), mimetype='image/jpeg')
            
            logger.error("Falha ao capturar frame")
            return jsonify({"error": "Não foi possível capturar frame"}), 500
            
    except Exception as e:
        logger.error(f"Erro ao capturar snapshot: {str(e)}")
        # Reseta a conexão em caso de erro
        if capture is not None:
            capture.release()
        return jsonify({"error": str(e)}), 500

@app.route('/stream')
def stream():
    """Endpoint para streaming contínuo (opcional)"""
    def generate():
        while True:
            try:
                cap = get_camera_connection()
                if cap is None:
                    break
                
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Codifica frame
                _, buffer = cv2.imencode('.jpg', frame)
                
                # Retorna no formato multipart
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
                
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                logger.error(f"Erro no stream: {str(e)}")
                break
    
    return Response(
        generate(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

@app.route('/health')
def health():
    """Verifica se o servidor está funcionando"""
    try:
        cap = get_camera_connection()
        status = "online" if cap and cap.isOpened() else "offline"
        return jsonify({
            "status": status,
            "rtsp_url": RTSP_URL,
            "timestamp": time.time()
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@app.route('/')
def index():
    """Página inicial com informações"""
    return """
    <html>
    <head>
        <title>RTSP Snapshot Server</title>
        <style>
            body { font-family: Arial; padding: 20px; background: #f5f5f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }
            h1 { color: #2c3e50; }
            .endpoint { background: #ecf0f1; padding: 10px; margin: 10px 0; border-radius: 4px; }
            img { max-width: 100%; border: 2px solid #3498db; border-radius: 8px; margin-top: 20px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎥 RTSP Snapshot Server</h1>
            <p>Servidor rodando com sucesso!</p>
            
            <h3>Endpoints disponíveis:</h3>
            <div class="endpoint">
                <strong>GET /snapshot</strong> - Retorna um snapshot único da câmera
            </div>
            <div class="endpoint">
                <strong>GET /stream</strong> - Stream contínuo de vídeo
            </div>
            <div class="endpoint">
                <strong>GET /health</strong> - Status do servidor e da câmera
            </div>
            
            <h3>Preview da câmera:</h3>
            <img src="/snapshot" id="preview">
            
            <script>
                // Atualiza preview a cada 1 segundo
                setInterval(() => {
                    document.getElementById('preview').src = '/snapshot?t=' + new Date().getTime();
                }, 10000);
            </script>
        </div>
    </body>
    </html>
    """

# Cleanup ao finalizar
@app.teardown_appcontext
def cleanup(error=None):
    global capture
    if capture is not None:
        capture.release()
        capture = None

if __name__ == '__main__':
    logger.info("Iniciando servidor RTSP Snapshot...")
    logger.info(f"Stream RTSP: {RTSP_URL}")
    logger.info("Servidor disponível em: http://localhost:3000")
    
    app.run(
        host='0.0.0.0',
        port=3000,
        debug=False,
        threaded=True
    )
