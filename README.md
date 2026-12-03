#BaziGarr UPI QR Code Generator

<p align="center">
  <strong>A Gradient-Style UPI QR Code Generator for Termux & Kali Linux</strong>
</p><p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Platform-Termux%20%7C%20Kali%20Linux-green?style=for-the-badge">
  <img src="https://img.shields.io/badge/Status-Active-success?style=for-the-badge">
</p>---

About

BaziGarr UPI QR Code Generator is a Python-based tool designed to generate customized UPI payment QR codes with a beautiful green-to-cyan-to-blue gradient design.

It features a clean terminal interface, rounded QR modules, payment application logos and automatic image saving.

Designed for Termux (Android) and Kali Linux users.

#Features

- Generate UPI payment QR codes instantly.
- Green, cyan and blue gradient QR design.
- Rounded QR code modules.
- Custom UPI ID support.
- Custom Scan & Pay heading.
- PhonePe, Google Pay and Paytm logos.
- Terminal QR code preview.
- Save QR codes as PNG images.
- Automatic date and time-based filenames.
- Automatic output directory creation.
- Supports Termux and Kali Linux.
- Simple interactive terminal interface.

#Preview

The generated QR code image includes:

- Scan & Pay heading.
- UPI ID displayed below the heading.
- Large gradient QR code.
- PhonePe, Google Pay and Paytm logos.
- Clean white background.

---

🚀 Installation & Setup

<blockquote>
  <strong>Choose your platform and follow the installation steps below.</strong>
  <br>
  Each command has its own code block so you can copy it directly.
</blockquote>📱 Termux Installation (Android)

STEP 01 — Update Termux packages
```
pkg update && pkg upgrade -y
```
STEP 02 — Install Python and Git

pkg install python git -y

STEP 03 — Allow storage permission

termux-setup-storage

STEP 04 — Clone the repository

git clone https://github.com/hckrr-bazigarr/UPI-QR-GENERETOR.git

STEP 05 — Open the project directory

cd UPI-QR-GENERETOR

STEP 06 — Install required Python libraries

pip install -r requirements.txt

STEP 07 — Launch the generator

python upi_qr.py

<text> <strong> <text color="success" inline>✓</text> Termux installation complete!</strong> </text>

---

🐉 Kali Linux Installation

STEP 01 — Update system packages

sudo apt update

STEP 02 — Install Python, Git and virtual environment

sudo apt install python3 python3-venv python3-pip git -y

STEP 03 — Clone the repository

git clone https://github.com/hckrr-bazigarr/UPI-QR-GENERETOR.git

STEP 04 — Open the project directory

cd UPI-QR-GENERETOR

STEP 05 — Create a virtual environment

python3 -m venv venv

STEP 06 — Activate the virtual environment

source venv/bin/activate

STEP 07 — Install required Python libraries

pip install -r requirements.txt

STEP 08 — Launch the generator

python3 upi_qr.py

<text color="success" weight="semibold">✓ Kali Linux installation complete!</text>

---

Python Requirements

The project uses the following Python libraries:

qrcode[pil]
Pillow
rich

Usage

1. Start the Python program.
2. Enter your UPI ID.
3. The generator creates your customized QR code.
4. Preview the QR code in your terminal.
5. Choose "Y" to save the generated image or "N" to skip.
6. Select "1" to generate another QR code or "2" to exit.

Output Location

Termux (Android)

/storage/emulated/0/Pictures/UPI_QR/

Kali Linux

~/Pictures/UPI_QR/

Output Filename

BAZIGAR_UPI_DD_MM_HH-MM.png

The filename includes the date, month and time of generation.

Developer

<p align="center">
  <strong>Developed by BaziGarr</strong>
</p><p align="center">
  <a href="https://github.com/hckrr-bazigarr">
    <img src="https://img.shields.io/badge/GitHub-hckrr--bazigarr-181717?style=for-the-badge&logo=github&logoColor=white">
  </a>
</p><p align="center">
  <a href="https://www.instagram.com/hckr__bazigarr/">
    <img src="https://img.shields.io/badge/Instagram-hckr__bazigarr-E4405F?style=for-the-badge&logo=instagram&logoColor=white">
  </a>
</p>---

Disclaimer

This project is intended for educational and personal use.

- Always verify your UPI ID before generating a QR code.
- Verify payment details before making any transaction.
- This tool only generates QR codes; it does not process or verify payments.
- PhonePe, Google Pay and Paytm are trademarks of their respective owners.

<p align="center">
  <strong>Made with Python by BaziGarr.</strong>
</p>
