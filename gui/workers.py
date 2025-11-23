from PyQt6.QtCore import QThread, pyqtSignal
from core.processor import VideoProcessor

class BackgroundRemovalWorker(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, input_path, output_path):
        super().__init__()
        self.processor = VideoProcessor(input_path, output_path)

    def run(self):
        try:
            self.processor.process_video(self.update_progress)
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))

    def update_progress(self, value):
        self.progress.emit(value)
