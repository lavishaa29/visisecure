import sys
import cv2
import numpy as np
import tensorflow as tf
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QPushButton, QLineEdit, QMessageBox
from PySide6.QtGui import QImage, QPixmap, QPainter, QPen, QColor
from PySide6.QtCore import QTimer, Qt

# Load the pre-trained mask detection model
model = tf.keras.models.load_model("VisiSecure_mask_model.h5")

class ATMMaskDetectionGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ATM Mask Detection System")
        self.setGeometry(100, 100, 800, 600)

        self.layout = QVBoxLayout()

        # Video Feed Label
        self.video_label = QLabel(self)
        self.layout.addWidget(self.video_label)

        # Mask Status Label
        self.status_label = QLabel("Scanning for Mask...", self)
        self.layout.addWidget(self.status_label)

        # PIN Input Field
        self.pin_input = QLineEdit(self)
        self.pin_input.setPlaceholderText("Enter ATM PIN")
        self.pin_input.setEchoMode(QLineEdit.Password)
        self.pin_input.setEnabled(False)  # Initially disabled
        self.layout.addWidget(self.pin_input)

        # Submit Button
        self.submit_button = QPushButton("Proceed", self)
        self.submit_button.clicked.connect(self.process_transaction)
        self.submit_button.setEnabled(False)  # Initially disabled
        self.layout.addWidget(self.submit_button)

        self.setLayout(self.layout)

        # OpenCV Video Capture
        self.cap = cv2.VideoCapture(0)

        # Timer to update frames
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

        # Scanning animation variables
        self.scan_position = 0
        self.scan_direction = 10  # Speed of scanning line
        self.mask_detected = False

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame.shape
            bytes_per_line = ch * w
            qimg = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)

            # Convert to pixmap
            pixmap = QPixmap.fromImage(qimg)
            overlay = pixmap.copy()
            painter = QPainter(overlay)

            # Apply grey outside the oval (transparent inside)
            mask = QPixmap(w, h)
            mask.fill(QColor(0, 0, 0, 150))  # Grey overlay
            mask_painter = QPainter(mask)
            mask_painter.setCompositionMode(QPainter.CompositionMode_Source)
            mask_painter.fillRect(0, 0, w, h, QColor(0, 0, 0, 150))  # Grey background
            mask_painter.setCompositionMode(QPainter.CompositionMode_Clear)
            face_x, face_y, face_w, face_h = int(w * 0.35), int(h * 0.15), int(w * 0.3), int(h * 0.6)
            mask_painter.drawEllipse(face_x, face_y, face_w, face_h)  # Fully transparent oval
            mask_painter.end()
            painter.drawPixmap(0, 0, mask)
            painter.end()

            # Mask detection
            self.mask_detected = self.detect_mask(frame)

            # Draw scanning animation
            painter = QPainter(overlay)
            line_color = QColor(255, 0, 0) if self.mask_detected else QColor(0, 255, 0)  # Red if mask, green otherwise
            pen = QPen(line_color, 4)
            painter.setPen(pen)

            # Draw horizontal scanning line
            painter.drawLine(0, self.scan_position, w, self.scan_position)
            painter.end()

            # Update scan position
            self.scan_position += self.scan_direction
            if self.scan_position >= h or self.scan_position <= 0:
                self.scan_direction *= -1  # Reverse direction

            # Display the frame with overlay
            self.video_label.setPixmap(overlay)

            # Update UI based on mask detection
            if self.mask_detected:
                self.status_label.setText("Mask Detected ❌ Remove mask to proceed")
                self.pin_input.setEnabled(False)
                self.submit_button.setEnabled(False)
                # Show error message if mask detected
                QMessageBox.warning(self, "Mask Detected", "Please remove your mask to proceed.")
            else:
                self.status_label.setText("No Mask Detected ✅ Proceed")
                self.pin_input.setEnabled(True)
                self.submit_button.setEnabled(True)

    def detect_mask(self, frame):
        # Preprocess the frame for the model
        img = cv2.resize(frame, (224, 224))  # Resize to model's input shape
        img = img / 255.0  # Normalize pixel values
        img = np.expand_dims(img, axis=0)  # Add batch dimension

        # Predict mask/no-mask
        prediction = model.predict(img)
        return prediction[0][0] > 0.5  # Assuming binary classification (1 = Mask, 0 = No Mask)

    def process_transaction(self):
        pin = self.pin_input.text()
        if len(pin) == 4 and pin.isdigit():
            QMessageBox.information(self, "Transaction", "ATM Access Granted!")
        else:
            QMessageBox.warning(self, "Error", "Invalid PIN! Enter a 4-digit PIN.")

    def closeEvent(self, event):
        self.cap.release()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ATMMaskDetectionGUI()
    window.show()
    sys.exit(app.exec())
