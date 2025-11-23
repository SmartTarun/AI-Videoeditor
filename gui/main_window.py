import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QProgressBar, QMessageBox)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QPixmap, QImage
import cv2

from gui.workers import BackgroundRemovalWorker

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Video Background Remover")
        self.resize(1000, 700)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Video Preview
        self.video_label = QLabel("Video Preview")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setStyleSheet("border: 2px dashed #aaa; background-color: #f0f0f0;")
        self.video_label.setMinimumSize(640, 360)
        self.layout.addWidget(self.video_label)

        # Controls
        self.controls_layout = QHBoxLayout()
        
        self.btn_load = QPushButton("Load Video")
        self.btn_load.clicked.connect(self.load_video)
        self.controls_layout.addWidget(self.btn_load)

        self.btn_process = QPushButton("Remove Background")
        self.btn_process.clicked.connect(self.start_processing)
        self.btn_process.setEnabled(False)
        self.controls_layout.addWidget(self.btn_process)

        self.layout.addLayout(self.controls_layout)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready")
        self.layout.addWidget(self.status_label)

        # State
        self.input_path = None
        self.worker = None

    def load_video(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Video", "", "Video Files (*.mp4 *.avi *.mov *.mkv)")
        if file_path:
            self.input_path = file_path
            self.status_label.setText(f"Loaded: {os.path.basename(file_path)}")
            self.btn_process.setEnabled(True)
            self.show_preview(file_path)

    def show_preview(self, path):
        cap = cv2.VideoCapture(path)
        ret, frame = cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame.shape
            bytes_per_line = ch * w
            qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
            self.video_label.setPixmap(QPixmap.fromImage(qt_image).scaled(
                self.video_label.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        cap.release()

    def start_processing(self):
        if not self.input_path:
            return

        save_path, _ = QFileDialog.getSaveFileName(self, "Save Video", "", "Video Files (*.mp4)")
        if not save_path:
            return

        self.btn_load.setEnabled(False)
        self.btn_process.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Processing...")

        self.worker = BackgroundRemovalWorker(self.input_path, save_path)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.processing_finished)
        self.worker.error.connect(self.processing_error)
        self.worker.start()

    @pyqtSlot(int)
    def update_progress(self, value):
        self.progress_bar.setValue(value)

    @pyqtSlot()
    def processing_finished(self):
        self.status_label.setText("Processing Complete!")
        self.btn_load.setEnabled(True)
        self.btn_process.setEnabled(True)
        self.progress_bar.setVisible(False)
        QMessageBox.information(self, "Success", "Video background removed successfully!")

    @pyqtSlot(str)
    def processing_error(self, message):
        self.status_label.setText("Error occurred")
        self.btn_load.setEnabled(True)
        self.btn_process.setEnabled(True)
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "Error", f"An error occurred:\n{message}")
