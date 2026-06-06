import sys
import subprocess
import time
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLineEdit, QTextEdit, QFileDialog, 
                             QLabel, QFrame)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QFont

# 1. ARKA PLAN İŞÇİSİ (Arayüzün donmasını engeller)
class AramaMotoruThread(QThread):
    sonuc_sinyali = pyqtSignal(str)
    sure_sinyali = pyqtSignal(str)
    hata_sinyali = pyqtSignal(str)

    def __init__(self, exe_yolu, kelime, klasor):
        super().__init__()
        self.exe_yolu = exe_yolu
        self.kelime = kelime
        self.klasor = klasor

    def run(self):
        try:
            # Rust motorunu çalıştır
            islem = subprocess.run(
                [self.exe_yolu, self.kelime, self.klasor], 
                capture_output=True, 
                text=True, 
                encoding="utf-8"
            )

            cikti = islem.stdout.strip()
            
            # Rust'ın içine koyduğumuz gerçek kronometreyi bul ve ayıkla
            gercek_sure = "Bilinmiyor"
            if "[RUST_GERCEK_SURE:" in cikti:
                bolunmus = cikti.split("[RUST_GERCEK_SURE:")
                gercek_sure = bolunmus[1].replace("]", "").strip()
                cikti = bolunmus[0].strip() # Etiketi ekrandan sil

            if cikti:
                self.sonuc_sinyali.emit(cikti)
            else:
                self.sonuc_sinyali.emit("Kelime bu klasörde bulunamadı.")
            
            self.sure_sinyali.emit(f"⚡ Saf Rust Motoru Süresi: {gercek_sure} ms")

        except FileNotFoundError:
            self.hata_sinyali.emit("HATA: hizli_arama.exe bulunamadı!\n'cargo build --release' yaptığından emin ol.")
        except Exception as e:
            self.hata_sinyali.emit(f"Beklenmeyen bir hata oluştu: {str(e)}")

# 2. ANA ARAYÜZ (Modern ve Karanlık Tema)
class ModernAramaArayuzu(QWidget):
    def __init__(self):
        super().__init__()
        self.secili_klasor = ""
        self.arayuzu_kur()
        self.stilleri_uygula()

    def arayuzu_kur(self):
        self.setWindowTitle("Süper Hızlı Arama Motoru v1.0")
        self.resize(800, 600)

        ana_layout = QVBoxLayout()
        ana_layout.setContentsMargins(20, 20, 20, 20)
        ana_layout.setSpacing(15)

        # Üst Başlık
        baslik = QLabel("SİSTEM PROGRAMLAMA: HIZLI ARAMA MOTORU")
        baslik.setFont(QFont("Segoe UI", 16, QFont.Bold))
        baslik.setAlignment(Qt.AlignCenter)
        baslik.setObjectName("baslik")
        ana_layout.addWidget(baslik)

        # Ayraç Çizgisi
        cizgi = QFrame()
        cizgi.setFrameShape(QFrame.HLine)
        cizgi.setFrameShadow(QFrame.Sunken)
        cizgi.setObjectName("cizgi")
        ana_layout.addWidget(cizgi)

        # Kelime Giriş Alanı
        self.kelime_input = QLineEdit()
        self.kelime_input.setPlaceholderText("Aranacak kelimeyi girin...")
        self.kelime_input.setFont(QFont("Segoe UI", 12))
        self.kelime_input.returnPressed.connect(self.aramayi_baslat) # Enter tuşuna basınca arar
        ana_layout.addWidget(self.kelime_input)

        # Klasör Seçim Alanı
        klasor_layout = QHBoxLayout()
        self.klasor_buton = QPushButton("📂 Klasör Seç")
        self.klasor_buton.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.klasor_buton.setCursor(Qt.PointingHandCursor)
        self.klasor_buton.clicked.connect(self.klasor_sec)
        
        self.klasor_label = QLabel("Henüz bir klasör seçilmedi.")
        self.klasor_label.setFont(QFont("Segoe UI", 10))
        self.klasor_label.setWordWrap(True)
        self.klasor_label.setStyleSheet("color: #aaaaaa;")

        klasor_layout.addWidget(self.klasor_buton)
        klasor_layout.addWidget(self.klasor_label, stretch=1)
        ana_layout.addLayout(klasor_layout)

        # Arama Başlat Butonu
        self.arama_buton = QPushButton("🚀 Aramayı Başlat")
        self.arama_buton.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.arama_buton.setCursor(Qt.PointingHandCursor)
        self.arama_buton.clicked.connect(self.aramayi_baslat)
        ana_layout.addWidget(self.arama_buton)

        # Durum ve Süre Bilgisi Ekranı
        self.durum_label = QLabel("Hazır.")
        self.durum_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.durum_label.setObjectName("durum_label")
        ana_layout.addWidget(self.durum_label)

        # Sonuç Ekranı (Terminal Görünümü)
        self.sonuc_ekrani = QTextEdit()
        self.sonuc_ekrani.setReadOnly(True)
        self.sonuc_ekrani.setFont(QFont("Consolas", 11)) # Yazılımcı fontu
        ana_layout.addWidget(self.sonuc_ekrani)

        self.setLayout(ana_layout)

    def stilleri_uygula(self):
        # Modern, profesyonel Dark Theme (Karanlık Tema)
        stil = """
        QWidget {
            background-color: #1e1e1e;
            color: #d4d4d4;
        }
        QLabel#baslik {
            color: #569cd6;
            margin-bottom: 10px;
        }
        QLabel#durum_label {
            color: #4ec9b0;
        }
        QFrame#cizgi {
            background-color: #333333;
        }
        QLineEdit {
            background-color: #2d2d2d;
            border: 1px solid #3c3c3c;
            border-radius: 5px;
            padding: 10px;
            color: #ffffff;
        }
        QLineEdit:focus {
            border: 1px solid #007acc;
        }
        QPushButton {
            background-color: #0e639c;
            color: white;
            border: none;
            border-radius: 5px;
            padding: 10px 15px;
        }
        QPushButton:hover {
            background-color: #1177bb;
        }
        QPushButton:pressed {
            background-color: #094771;
        }
        QPushButton:disabled {
            background-color: #4d4d4d;
            color: #888888;
        }
        QTextEdit {
            background-color: #1e1e1e;
            border: 1px solid #3c3c3c;
            border-radius: 5px;
            padding: 10px;
            color: #ce9178; /* String rengi */
        }
        """
        self.setStyleSheet(stil)

    def klasor_sec(self):
        klasor = QFileDialog.getExistingDirectory(self, "Arama Yapılacak Klasörü Seçin")
        if klasor:
            self.secili_klasor = klasor
            self.klasor_label.setText(klasor)

    def aramayi_baslat(self):
        kelime = self.kelime_input.text()
        if not kelime or not self.secili_klasor:
            self.durum_label.setText("⚠️ Lütfen önce bir kelime yazın ve klasör seçin!")
            self.durum_label.setStyleSheet("color: #f48771;")
            return

        # Arama başlarken butonu kilitle ve ekranı temizle
        self.arama_buton.setEnabled(False)
        self.arama_buton.setText("⏳ Aranıyor...")
        self.sonuc_ekrani.clear()
        self.durum_label.setText("Motor çalışıyor, disk taranıyor...")
        self.durum_label.setStyleSheet("color: #d7ba7d;")

        exe_yolu = r"target\release\hizli_arama.exe"

        # Arka plan işçisini başlat
        self.arama_thread = AramaMotoruThread(exe_yolu, kelime, self.secili_klasor)
        self.arama_thread.sonuc_sinyali.connect(self.sonuc_goster)
        self.arama_thread.sure_sinyali.connect(self.sure_goster)
        self.arama_thread.hata_sinyali.connect(self.hata_goster)
        self.arama_thread.finished.connect(self.arama_bitti)
        self.arama_thread.start()

    def sonuc_goster(self, sonuc):
        self.sonuc_ekrani.setText(sonuc)

    def sure_goster(self, sure_mesaji):
        self.durum_label.setText(sure_mesaji)
        self.durum_label.setStyleSheet("color: #4ec9b0;")

    def hata_goster(self, hata_mesaji):
        self.durum_label.setText("BİR HATA OLUŞTU!")
        self.durum_label.setStyleSheet("color: #f14c4c;")
        self.sonuc_ekrani.setText(hata_mesaji)

    def arama_bitti(self):
        # İşlem bitince butonu tekrar aktif et
        self.arama_buton.setEnabled(True)
        self.arama_buton.setText("🚀 Aramayı Başlat")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = ModernAramaArayuzu()
    pencere.show()
    sys.exit(app.exec_())