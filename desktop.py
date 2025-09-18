import threading
import webview
from start import app  # seu arquivo Flask app.py ou app package

def start_flask():
    # Rodar Flask no background, desativando debug para produção local
    app.run(port=5000, debug=False)

if __name__ == '__main__':    
    # Roda Flask em uma thread para não travar o main thread
    flask_thread = threading.Thread(target=start_flask)
    flask_thread.daemon = True
    flask_thread.start()

    # Abre janela desktop com PyWebView apontando para o servidor local Flask
    webview.create_window("Chamados ao TI", "http://127.0.0.1:5000")
    webview.start()