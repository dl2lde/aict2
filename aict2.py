import sys
import cv2
import os
import numpy as np

from astropy.io import fits
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap


class AICT(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Lucas - Astro Image Color Tool (AICT)")
        self.resize(1400, 720)

        self.original_image = None
        self.base_image = None
        self.processed = None
        self.show_processed = True

        # ===== PREVIEW =====
        self.label = QLabel()
        self.label.setAlignment(Qt.AlignCenter)

        # ===== BUTTONS =====
        self.load_btn = QPushButton("Load Image")
        self.load_btn.clicked.connect(self.load_image)

        self.save_btn = QPushButton("Save Image")
        self.save_btn.clicked.connect(self.save_image)

        self.toggle_btn = QPushButton("Show Original")
        self.toggle_btn.clicked.connect(self.toggle_view)

        self.apply_btn = QPushButton("Apply")
        self.apply_btn.clicked.connect(self.apply_changes)

        self.reset_btn = QPushButton("Reset")
        self.reset_btn.clicked.connect(self.reset_image)

        self.brand_label = QLabel("© 2026 by Lucas V. - AstroImage Color Tool - v1.3")
        self.brand_label.setAlignment(Qt.AlignCenter)

        # ===== CHECKBOXES =====
        self.star_protect = QCheckBox("Star Protection")
        self.star_protect.setChecked(True)

        self.desat_stars = QCheckBox("Desaturate Stars")

        self.enable_color = QCheckBox("Enable Color Balance")
        self.enable_color.setChecked(True)

        self.enable_curve = QCheckBox("Enable Curve")
        self.enable_curve.setChecked(True)

        self.enable_sat = QCheckBox("Enable Saturation")

        self.enable_bg = QCheckBox("Enable Background Neutralization")

        # ===== COLOR MODE (FIXED) =====
        self.color_mode = QButtonGroup(self)

        self.rb_low = QRadioButton("Low")
        self.rb_lowmid = QRadioButton("Low-Mid")
        self.rb_mid = QRadioButton("Mid")
        self.rb_midhigh = QRadioButton("Mid-High")
        self.rb_high = QRadioButton("High")

        self.rb_mid.setChecked(True)

        self.color_mode.addButton(self.rb_low, 0)
        self.color_mode.addButton(self.rb_lowmid, 1)
        self.color_mode.addButton(self.rb_mid, 2)
        self.color_mode.addButton(self.rb_midhigh, 3)
        self.color_mode.addButton(self.rb_high, 4)

        # ===== CURVE MODE =====
        self.curve_mode = QButtonGroup(self)
        self.cb_master = QRadioButton("M")
        self.cb_lum = QRadioButton("L")
        self.cb_r = QRadioButton("R")
        self.cb_g = QRadioButton("G")
        self.cb_b = QRadioButton("B")
        self.cb_master.setChecked(True)

        self.curve_mode.addButton(self.cb_master, 0)
        self.curve_mode.addButton(self.cb_lum, 1)
        self.curve_mode.addButton(self.cb_r, 2)
        self.curve_mode.addButton(self.cb_g, 3)
        self.curve_mode.addButton(self.cb_b, 4)

        # ===== SLIDERS =====
        self.r_slider, self.r_label = self.create_slider("Cyan/Red")
        self.g_slider, self.g_label = self.create_slider("Magenta/Green")
        self.b_slider, self.b_label = self.create_slider("Yellow/Blue")

        self.curve_slider = QSlider(Qt.Horizontal)
        self.curve_slider.setRange(50, 150)
        self.curve_slider.setValue(100)
        self.curve_label = QLabel("Curve: 1.00")

        self.sat_slider = QSlider(Qt.Horizontal)
        self.sat_slider.setRange(0, 200)
        self.sat_slider.setValue(100)
        self.sat_label = QLabel("Saturation: 1.00")

        self.bg_slider = QSlider(Qt.Horizontal)
        self.bg_slider.setRange(0, 100)
        self.bg_slider.setValue(0)
        self.bg_label = QLabel("Background Neutralize: 0.00")

        # ===== CONNECT =====
        widgets = [
            self.r_slider, self.g_slider, self.b_slider,
            self.curve_slider, self.sat_slider, self.bg_slider,
            self.star_protect, self.desat_stars,
            self.enable_color, self.enable_curve,
            self.enable_sat, self.enable_bg,
            self.rb_low, self.rb_lowmid, self.rb_mid, self.rb_midhigh, self.rb_high,
            self.cb_master, self.cb_lum, self.cb_r, self.cb_g, self.cb_b
        ]

        for w in widgets:
            if isinstance(w, QSlider):
                w.valueChanged.connect(self.update_preview)
            else:
                w.toggled.connect(self.update_preview)

        # ===== LAYOUT =====
        main = QHBoxLayout()

        left = QVBoxLayout()
        left.addWidget(self.brand_label)
        left.addSpacing(30)

        left.addWidget(self.star_protect)
        left.addWidget(self.desat_stars)

        left.addWidget(self.enable_color)
        left.addWidget(self.enable_curve)
        left.addWidget(self.enable_sat)
        left.addWidget(self.enable_bg)

        left.addSpacing(15)

        cm = QHBoxLayout()
        cm.addWidget(self.rb_low)
        cm.addWidget(self.rb_lowmid)
        cm.addWidget(self.rb_mid)
        cm.addWidget(self.rb_midhigh)
        cm.addWidget(self.rb_high)
        left.addLayout(cm)

        left.addWidget(self.r_label)
        left.addWidget(self.r_slider)
        left.addWidget(self.g_label)
        left.addWidget(self.g_slider)
        left.addWidget(self.b_label)
        left.addWidget(self.b_slider)

        left.addSpacing(15)

        cv = QHBoxLayout()
        cv.addWidget(self.cb_master)
        cv.addWidget(self.cb_lum)
        cv.addWidget(self.cb_r)
        cv.addWidget(self.cb_g)
        cv.addWidget(self.cb_b)
        left.addLayout(cv)

        left.addWidget(self.curve_label)
        left.addWidget(self.curve_slider)

        left.addSpacing(15)

        left.addWidget(self.sat_label)
        left.addWidget(self.sat_slider)

        left.addWidget(self.bg_label)
        left.addWidget(self.bg_slider)

        left.addStretch()

        scroll = QScrollArea()
        scroll_widget = QWidget()
        scroll_widget.setLayout(left)
        scroll.setWidget(scroll_widget)
        scroll.setWidgetResizable(True)

        right = QVBoxLayout()
        right.addWidget(self.label)

        bottom = QHBoxLayout()

        left_btns = QHBoxLayout()
        left_btns.addWidget(self.load_btn)
        left_btns.addWidget(self.save_btn)

        right_btns = QHBoxLayout()
        right_btns.addWidget(self.toggle_btn)
        right_btns.addWidget(self.apply_btn)
        right_btns.addWidget(self.reset_btn)

        bottom.addLayout(left_btns)
        bottom.addStretch()
        bottom.addLayout(right_btns)

        right.addLayout(bottom)

        main.addWidget(scroll, 3)
        main.addLayout(right, 7)

        container = QWidget()
        container.setLayout(main)
        self.setCentralWidget(container)

        self.apply_style()

    def apply_style(self):
        self.setStyleSheet("""
            QWidget { background-color: #1e1e1e; color: #cccccc; }
            QPushButton { background-color: #2a2a2a; border: 1px solid #444; padding: 6px; }
            QPushButton:hover { background-color: #3a3a3a; }
            QSlider::handle:horizontal { background: #00bcd4; width: 12px; }
            QRadioButton::indicator:checked { background-color: #00bcd4; }
        """)
        self.brand_label.setStyleSheet("color: #2ec4c7; font-style: italic; font-size: 16px;")

    def create_slider(self, text):
        label = QLabel(f"{text}: 0")
        slider = QSlider(Qt.Horizontal)
        slider.setRange(-50, 50)

        def update():
            label.setText(f"{text}: {slider.value()}")

        slider.valueChanged.connect(update)
        return slider, label

    def load_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open",
            "",
            "Images (*.tif *.tiff *.png *.jpg *.jpeg *.fit *.fits *.fts)"
        )
        if not path:
            return

        # ===== FITS =====
        if path.lower().endswith((".fit", ".fits", ".fts")):
            hdul = fits.open(path)
            data = hdul[0].data.astype(np.float32)
            hdul.close()

            # (3,H,W) → (H,W,3)
            if data.ndim == 3 and data.shape[0] == 3:
                data = np.transpose(data, (1, 2, 0))

            # grayscale → RGB
            if data.ndim == 2:
                data = np.stack([data]*3, axis=-1)

            # normalizare 0–1
            data = data - np.nanmin(data)
            maxv = np.nanmax(data)
            if maxv > 0:
                data = data / maxv

            # RGB → BGR pentru OpenCV
            data = cv2.cvtColor(data, cv2.COLOR_RGB2BGR)

            self.original_image = data.copy()
            self.base_image = data.copy()
            self.update_preview()
            return

        # ===== TIFF / PNG / JPG =====
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)

        if img is None:
            return

        # 16-bit TIFF
        if img.dtype == np.uint16:
            img = img.astype(np.float32) / 65535.0
        else:
            img = img.astype(np.float32) / 255.0

        # grayscale → RGB
        if img.ndim == 2:
            img = np.stack([img, img, img], axis=-1)

        # BGR → BGR (nu schimbăm ordinea)
        self.original_image = img.copy()
        self.base_image = img.copy()
        self.update_preview()

    def get_star_mask(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        mask = gray > np.percentile(gray, 99.85)
        return cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)

    def get_tonal_mask(self, img):
        luma = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        low = np.clip(1 - luma*5, 0, 1)
        lowmid = np.clip(1 - abs(luma-0.25)*4, 0, 1)
        mid = np.clip(1 - abs(luma-0.5)*4, 0, 1)
        midhigh = np.clip(1 - abs(luma-0.75)*4, 0, 1)
        high = np.clip((luma-0.8)*5, 0, 1)

        idx = self.color_mode.checkedId()
        return [low, lowmid, mid, midhigh, high][idx if idx >= 0 else 2]

    def apply_color(self, img):
        r, g, b = [s.value()/100 for s in [self.r_slider, self.g_slider, self.b_slider]]
        weight = self.get_tonal_mask(img)

        img[...,2] += weight*r
        img[...,1] += weight*g
        img[...,0] += weight*b

        return np.clip(img, 0, 1)

    def apply_curve(self, img):
        gamma = self.curve_slider.value()/100
        self.curve_label.setText(f"Curve: {gamma:.2f}")

        weight = self.get_tonal_mask(img)
        mode = self.curve_mode.checkedId()

        if mode == 0:
            curve = np.clip(
                img + (gamma - 1.0) * 3.0 * (img - 0.5) * (1.0 - (2.0*img - 1.0)**2),
                0.0, 1.0
            )

        elif mode == 1:
            luma = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            l = np.power(luma, 1/gamma)
            curve = img * (l[...,None]/(luma+1e-6)[...,None])

        else:
            curve = img.copy()
            ch = [2,1,0][mode-2]
            curve[...,ch] = np.power(curve[...,ch], 1/gamma)

        return np.clip(img*(1-weight[...,None]) + curve*weight[...,None], 0, 1)

    def apply_saturation(self, img):
        sat = self.sat_slider.value()/100
        self.sat_label.setText(f"Saturation: {sat:.2f}")

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        weight = self.get_tonal_mask(img)

        sat_scaled = hsv[...,1] * sat
        hsv[...,1] = hsv[...,1]*(1-weight) + sat_scaled*weight

        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    def apply_background(self, img):
        strength = self.bg_slider.value()/100
        self.bg_label.setText(f"Background Neutralize: {strength:.2f}")

        luma = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        mask = np.clip(1 - luma*3, 0, 1)

        bg = img * mask[...,None]
        mean = np.mean(bg, axis=(0,1))

        img -= mask[...,None] * (mean - np.mean(mean)) * strength
        return np.clip(img, 0, 1)

    def process(self, img):
        img = img.copy()

        if self.star_protect.isChecked():
            mask = self.get_star_mask(img)
        else:
            mask = np.zeros(img.shape[:2], dtype=np.float32)

        starless = img * (1 - mask[...,None])
        stars = img * mask[...,None]

        if self.enable_color.isChecked():
            starless = self.apply_color(starless)

        if self.enable_curve.isChecked():
            starless = self.apply_curve(starless)

        if self.enable_sat.isChecked():
            starless = self.apply_saturation(starless)

        if self.enable_bg.isChecked():
            starless = self.apply_background(starless)

        if self.desat_stars.isChecked():
            gray = cv2.cvtColor(stars, cv2.COLOR_BGR2GRAY)[...,None]
            stars = gray

        return np.clip(starless + stars, 0, 1)

    def update_preview(self):
        if self.base_image is None:
            return

        self.processed = self.process(self.base_image)
        display = self.processed if self.show_processed else self.base_image

        img8 = (display * 255).astype(np.uint8)
        rgb = cv2.cvtColor(img8, cv2.COLOR_BGR2RGB)

        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch*w, QImage.Format_RGB888)

        self.label.setPixmap(QPixmap.fromImage(qimg).scaled(
            self.label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def toggle_view(self):
        self.show_processed = not self.show_processed
        self.toggle_btn.setText("Show Original" if self.show_processed else "Show Processed")
        self.update_preview()

    def apply_changes(self):
        if self.processed is not None:
            self.base_image = self.processed.copy()
            self.update_preview()

    def reset_image(self):
        if self.original_image is not None:
            self.base_image = self.original_image.copy()
            self.update_preview()

    def save_image(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save",
            "astro_color.tif",
            "TIFF 16-bit (*.tif);;PNG 8-bit (*.png);;JPEG 8-bit (*.jpg);;FITS (*.fits *.fit *.fts)"
        )
        if not path:
            return

        img = self.base_image  # float 0–1, BGR

        # ===== FITS =====
        if path.lower().endswith((".fit", ".fits", ".fts")):
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            rgb_fits = np.transpose(rgb, (2, 0, 1)).astype(np.float32)
            fits.PrimaryHDU(rgb_fits).writeto(path, overwrite=True)
            return

        # ===== TIFF =====
        cv2.imwrite(path, (img * 65535).astype(np.uint16))
        
        # ===== PNG / JPG (8-bit) =====
        img8 = np.clip(img * 255, 0, 255).astype(np.uint8)
        cv2.imwrite(path, img8)

        
if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = AICT()
    w.show()
    sys.exit(app.exec())