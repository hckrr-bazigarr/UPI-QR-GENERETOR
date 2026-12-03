BaziGarr UPI QR Code Generator

<p align="center">
  <strong>A Simple, Stylish and Customizable UPI QR Code Generator</strong>
</p><p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Platform-Termux%20%7C%20Kali%20Linux-green?style=for-the-badge">
  <img src="https://img.shields.io/badge/Status-Active-success?style=for-the-badge">
</p>---

About

BaziGarr UPI QR Code Generator is a Python-based tool that creates customized UPI payment QR codes with a clean design and colorful gradient modules.

It is designed to run on both Termux (Android) and Kali Linux.

Features

- Generate UPI payment QR codes.
- Custom "Scan & Pay" heading.
- Display your UPI ID below the heading.
- Green, cyan and blue gradient QR modules.
- Rounded QR code modules.
- PhonePe, Google Pay and Paytm logos.
- Automatic PNG image generation.
- Automatic date and time-based filenames.
- Supports Termux and Kali Linux.

Preview

The generated QR image includes:

- Scan & Pay heading
- UPI ID
- Gradient QR code
- PhonePe, Google Pay and Paytm logos

Requirements

- Python 3
- Git
- Internet connection for installation
- Required Python packages

Project Structure

BaziGarr-UPI-QR/
│
├── upi_qr.py
├── requirements.txt
├── install.sh
├── phonepe.png
├── googlepay.png
└── paytm.png

Installation

Termux (Android)

1. Update packages

pkg update && pkg upgrade -y

2. Install Python and Git

pkg install python git -y

3. Allow storage access

termux-setup-storage

4. Install Python requirements

pip install -r requirements.txt

5. Run the generator

python upi_qr.py

Kali Linux

1. Update packages

sudo apt update

2. Install Python, Git and venv

sudo apt install python3 python3-venv python3-pip git -y

3. Create a virtual environment

python3 -m venv venv

4. Activate the virtual environment

source venv/bin/activate

5. Install Python requirements

pip install -r requirements.txt

6. Run the generator

python3 upi_qr.py

Requirements File

The "requirements.txt" file contains:

qrcode[pil]
Pillow
rich

Usage

1. Start the script.
2. Enter your UPI ID when prompted.
3. The tool generates your UPI QR code.
4. The generated image is saved automatically.

Output Location

Termux:

/storage/emulated/0/Pictures/UPI_QR/

Kali Linux:

~/Pictures/UPI_QR/

Output Filename

Generated images use this naming format:

BAZIGAR_UPI_DD_MM_HH-MM.png

Disclaimer

This project is intended for legitimate UPI QR code generation. Always verify your UPI ID before sharing the generated QR code.

---

Developer

<p align="center">
  <strong>Developed by BaziGarr</strong>
</p><p align="center">
  <a href="https://github.com/hckrr-bazigarr">
    <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white">
  </a>
  <strong>hckrr-bazigarr</strong>
</p><p align="center">
  <a href="https://www.instagram.com/hckr__bazigarr/">
    <img src="https://img.shields.io/badge/Instagram-E4405F?style=for-the-badge&logo=instagram&logoColor=white">
  </a>
  <strong>hckr__bazigarr</strong>
</p><p align="center">
  <strong>© BaziGarr | All Rights Reserved</strong>
</p>
