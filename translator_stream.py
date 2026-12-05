import os
import sys
import time
import threading
import requests
import numpy as np
import soundcard as sc
import asyncio
from dotenv import load_dotenv
from gladiaio_sdk import (
    GladiaClient, 
    LiveV2InitRequest,
    LiveV2LanguageConfig,
    LiveV2MessagesConfig
)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTextEdit, QComboBox, QPushButton, QLabel, QFrame, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QTextCursor, QPainter, QPen, QColor

load_dotenv()

GLADIA_API_KEY = os.getenv("GLADIA_API_KEY")
DEEPL_API_KEY = os.getenv("DEEPL_API_KEY")

if not GLADIA_API_KEY or not DEEPL_API_KEY:
    print("ERROR: Keys not found in .env file!")
    sys.exit(1)

TARGET_LANGS = {
    "Russian": "RU",
    "English (US)": "EN-US",
    "English (UK)": "EN-GB",
    "German": "DE",
    "French": "FR",
    "Spanish": "ES",
    "Italian": "IT",
    "Ukrainian": "UK",
    "Polish": "PL",
    "Portuguese (Brazil)": "PT-BR",
    "Portuguese (Portugal)": "PT-PT",
    "Bulgarian": "BG",
    "Czech": "CS",
    "Danish": "DA",
    "Greek": "EL",
    "Estonian": "ET", 
    "Finnish": "FI", 
    "Hungarian": "HU", 
    "Lithuanian": "LT", 
    "Latvian": "LV", 
    "Norwegian": "NB", 
    "Romanian": "RO",
    "Slovak": "SK", 
    "Slovenian": "SL", 
    "Swedish": "SV",
    "Catalan": "CA",
    "Turkish": "TR",
    "Arabic": "AR",
    "Hebrew": "HE",
    "Hindi": "HI",
    "Punjabi": "PA",
    "Thai": "TH",
    "Vietnamese": "VI",
    "Chinese (Simplified)": "ZH",
    "Japanese": "JA",
    "Korean": "KO",
    "Indonesian": "ID"
}

class ResizeGrip(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setFixedSize(20, 20)
        self.setCursor(Qt.CursorShape.SizeFDiagCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor(150, 150, 150, 200))
        pen.setWidth(2)
        painter.setPen(pen)
        
        w = self.width()
        h = self.height()
        painter.drawLine(w - 4, h - 10, w - 10, h - 4)
        painter.drawLine(w - 4, h - 16, w - 16, h - 4)
        painter.drawLine(w - 4, h - 2, w - 2, h - 4)

class TranslatorWindow(QMainWindow):
    new_text_signal = pyqtSignal(str, str, str)
    status_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(600, 450)
        self.setMinimumSize(400, 300) 
        
        self.oldPos = self.pos()
        self.dragging = False
        
        self.resizing = False
        self.resize_margin = 15 
        
        self.running = True
        self.ws = None
        self.ws_loop = None
        self.target_mic = None
        self.raw_history = []
        self.is_saving = False 

        self.init_ui()
        self.start_threads()

    def init_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.central_widget.setStyleSheet("""
            QWidget {
                background-color: rgba(20, 20, 20, 0.95);
                border-radius: 15px;
            }
        """)
        
        main_layout = QVBoxLayout(self.central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Панель
        self.top_bar = QFrame()
        self.top_bar.setFixedHeight(45)
        self.top_bar.setStyleSheet("""
            QFrame {
                background-color: rgba(35, 35, 35, 0.95);
                border-top-left-radius: 15px;
                border-top-right-radius: 15px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            }
        """)
        top_layout = QHBoxLayout(self.top_bar)
        top_layout.setContentsMargins(15, 0, 15, 0)

        title = QLabel("🎙️ Live Translator")
        title.setStyleSheet("color: white; font-weight: bold; font-size: 14px; border: none; background: transparent;")
        
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(list(TARGET_LANGS.keys()))
        self.lang_combo.setStyleSheet("""
            QComboBox {
                background-color: rgba(255, 255, 255, 0.1); 
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.2); 
                border-radius: 5px; 
                padding: 4px 8px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: rgba(30, 30, 30, 0.95);
                color: white;
                selection-background-color: rgba(37, 99, 235, 0.8); /* Синий фон при наведении */
                selection-color: white;
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 5px;
            }
        """)

        btn_style = """
            QPushButton {
                background-color: transparent; color: #aaa;
                border: none; font-size: 16px; padding: 5px;
            }
            QPushButton:hover { color: white; background-color: rgba(255,255,255,0.1); border-radius: 5px; }
        """
        
        save_btn = QPushButton("💾")
        save_btn.setStyleSheet(btn_style)
        save_btn.clicked.connect(self.on_save)
        
        close_btn = QPushButton("✕")
        close_btn.setStyleSheet(btn_style.replace("#aaa", "#ff6666"))
        close_btn.clicked.connect(self.close)

        top_layout.addWidget(title)
        top_layout.addStretch()
        top_layout.addWidget(QLabel("Translate to:", styleSheet="color: #aaa; border: none; background: transparent;"))
        top_layout.addWidget(self.lang_combo)
        top_layout.addWidget(save_btn)
        top_layout.addWidget(close_btn)
        
        main_layout.addWidget(self.top_bar)

        # История
        self.history_text = QTextEdit()
        self.history_text.setReadOnly(True)
        self.history_text.setStyleSheet("""
            QTextEdit {
                background-color: transparent; color: white; border: none;
                padding: 10px 15px; font-family: 'Segoe UI', sans-serif;
            }
            QScrollBar:vertical {
                border: none; background: transparent; width: 8px; margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 0.2); border-radius: 4px; min-height: 20px;
            }
        """)
        main_layout.addWidget(self.history_text)

        self.status_label = QLabel("Searching for device A2DP SNK...")
        self.status_label.setStyleSheet("color: #888; padding: 10px 15px; border: none; background: transparent;")
        main_layout.addWidget(self.status_label)

        self.resize_grip = ResizeGrip(self)
        self.resize_grip.setFixedSize(20, 20)
        self.resize_grip.setStyleSheet("background: transparent;")
        self.resize_grip.setCursor(Qt.CursorShape.SizeFDiagCursor)
        self.resize_grip.setParent(self.central_widget)
        self.resize_grip.move(self.width() - 20, self.height() - 20)

        self.new_text_signal.connect(self._append_text)
        self.status_signal.connect(self._update_status)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.resize_grip.underMouse():
                self.resizing = True
                self.oldPos = event.globalPosition().toPoint()
            elif event.pos().y() < 45 and not self.is_in_resize_zone(event.pos()):
                self.dragging = True
                self.oldPos = event.globalPosition().toPoint()
            elif self.is_in_resize_zone(event.pos()):
                self.resizing = True
                self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.is_in_resize_zone(event.pos()) and not self.dragging and not self.resizing:
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif not self.dragging and not self.resizing:
            self.setCursor(Qt.CursorShape.ArrowCursor)

        if self.dragging:
            delta = event.globalPosition().toPoint() - self.oldPos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPosition().toPoint()
            
        if self.resizing:
            delta = event.globalPosition().toPoint() - self.oldPos
            new_width = max(self.minimumWidth(), self.width() + delta.x())
            new_height = max(self.minimumHeight(), self.height() + delta.y())
            self.resize(new_width, new_height)
            self.oldPos = event.globalPosition().toPoint()
            self.resize_grip.move(new_width - 20, new_height - 20)

    def mouseReleaseEvent(self, event):
        self.dragging = False
        self.resizing = False

    def is_in_resize_zone(self, pos):
        return pos.x() > self.width() - self.resize_margin and pos.y() > self.height() - self.resize_margin

    # Нитерфейс
    def _append_text(self, timestamp, original, translated):
        if self.is_saving: 
            return
            
        self.raw_history.append({"time": timestamp, "original": original, "translated": translated})
        
        cursor = self.history_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        
        cursor.insertHtml(f"<span style='color: #aaa; font-size: 11pt; font-style: italic;'>[{timestamp}] {original}</span><br>")
        cursor.insertHtml(f"<span style='color: #fff; font-size: 12pt; font-weight: bold;'>{translated}</span><br><br>")
        
        self.history_text.setTextCursor(cursor)
        self.history_text.ensureCursorVisible()

    def _update_status(self, text):
        self.status_label.setText(text)

    def on_save(self):
        if not self.raw_history or getattr(self, 'is_saving', False):
            return
            
        self.is_saving = True
    
        dialog = QFileDialog(self, "Save Translation History")
        dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True) 
        dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialog.setNameFilter("Text Files (*.txt)")
        dialog.setDefaultSuffix("txt")
        dialog.selectFile(f"translation_{time.strftime('%Y-%m-%d_%H-%M')}.txt")
        
        dialog.finished.connect(lambda result: self._write_file(dialog, result))
        dialog.open()

    def _write_file(self, dialog, result):
        try:
            if result == QFileDialog.DialogCode.Accepted:
                filename = dialog.selectedFiles()[0]
                history_copy = list(self.raw_history) 
                with open(filename, "w", encoding="utf-8") as f:
                    for item in history_copy:
                        f.write(f"[{item['time']}]\nOrinal: {item['original']}\nTranslated: {item['translated']}\n{'-'*40}\n")
                self._update_status(f"✅ Saved: {filename}")
        except Exception as e:
            self._update_status(f"❌ Error saving: {e}")
        finally:
            self.is_saving = False

    def closeEvent(self, event):
        self.running = False
        
        if self.ws:
            try:
                self.ws.stop_recording()
            except Exception:
                pass
                
        import os
        QApplication.quit()
        os._exit(0) 

    # Ловим звук
    def start_threads(self):
        self.worker = threading.Thread(target=self.audio_capture_loop, daemon=True)
        self.worker.start()
        
        self.ws_thread = threading.Thread(target=self.run_asyncio_loop, daemon=True)
        self.ws_thread.start()

    def audio_capture_loop(self):
        print("Searching for microphone device...")
        for mic in sc.all_microphones():
            if "A2DP SNK" in mic.name:
                self.target_mic = mic
                break
        
        if not self.target_mic:
            self.status_signal.emit("❌ Error: Device A2DP SNK not found.")
            return
            
        
        wait_time = 0
        while not self.ws and wait_time < 50:
            time.sleep(0.1)
            wait_time += 1
        
        if not self.ws:
            self.status_signal.emit("❌ Error: Gladia session not established.")
            return

        self.status_signal.emit("Warming up Gladia...")
        time.sleep(1.5)  

        self.status_signal.emit(f"Listening: {self.target_mic.name}")
        with self.target_mic.recorder(samplerate=16000, channels=1, blocksize=8000) as rec:
            while self.running:
                frames = rec.record(numframes=8000)
                pcm_int16 = (np.clip(frames, -1.0, 1.0) * 32767).astype(np.int16)
                
                if self.ws:
                    try:
                        self.ws.send_audio(pcm_int16.tobytes())
                    except Exception:
                        pass
        
    def run_asyncio_loop(self):
        self.ws_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.ws_loop)
        self.ws_loop.run_until_complete(self.gladia_stream())

    async def gladia_stream(self):
        self.status_signal.emit("Connecting to the Gladia...")
        client = GladiaClient(api_key=GLADIA_API_KEY)
        
        try:
            live_session = client.live().start_session(
                LiveV2InitRequest(
                    encoding="wav/pcm", sample_rate=16000, bit_depth=16, channels=1,
                    language_config=LiveV2LanguageConfig(code_switching=True),
                    messages_config=LiveV2MessagesConfig(receive_partial_transcripts=False)
                )
            )
            self.ws = live_session
            
            @live_session.on("message")
            def on_message(message):
                if message.type == "transcript" and message.data.is_final:
                    text = message.data.utterance.text
                    if text.strip():
                        lang_idx = self.lang_combo.currentIndex()
                        target_lang = list(TARGET_LANGS.values())[lang_idx]
                        
                        translated = self.translate(text, target_lang)
                        if translated:
                            timestamp = time.strftime("%H:%M:%S")
                            self.new_text_signal.emit(timestamp, text, translated)
            
            self.status_signal.emit("Listening (Live)...")
            while self.running:
                await asyncio.sleep(1)
                
        except Exception as e:
            self.status_signal.emit(f"❌ Error with Gladia: {e}")

    def translate(self, text, target_lang):
        url = "https://api-free.deepl.com/v2/translate"
        headers = {"Authorization": f"DeepL-Auth-Key {DEEPL_API_KEY}"}
        data = {"text": text, "target_lang": target_lang}
        try:
            r = requests.post(url, headers=headers, data=data)
            if r.status_code == 200:
                return r.json()["translations"][0]["text"]
        except Exception:
            pass
        return None

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TranslatorWindow()
    window.show()
    sys.exit(app.exec())