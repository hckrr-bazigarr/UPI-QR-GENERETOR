#!/data/data/com.termux/files/usr/bin/bash

set -e

echo "================================"
echo "   BAZIGARR UPI QR GENERATOR"
echo "        INSTALLER"
echo "================================"

echo
echo "[+] Installing Python dependencies..."

if ! command -v python >/dev/null 2>&1; then
    pkg install python -y
fi

if ! command -v curl >/dev/null 2>&1; then
    pkg install curl -y
fi

if ! command -v tar >/dev/null 2>&1; then
    pkg install tar -y
fi

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo
echo "[+] Checking terminal environment..."

if [ -d "$HOME/.termux" ] || [ -n "$TERMUX_VERSION" ]; then

    echo "[+] Termux detected!"
    echo "[+] Downloading JetBrainsMono Nerd Font..."

    TEMP_DIR="$(mktemp -d)"

    curl -fL \
      "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.tar.xz" \
      -o "$TEMP_DIR/font.tar.xz"

    tar -xJf "$TEMP_DIR/font.tar.xz" -C "$TEMP_DIR"

    FONT_FILE="$(find "$TEMP_DIR" -type f -iname 'JetBrainsMonoNerdFontMono-Regular.ttf' | head -n 1)"

    if [ -n "$FONT_FILE" ]; then

        mkdir -p "$HOME/.termux"

        if [ -f "$HOME/.termux/font.ttf" ]; then
            cp "$HOME/.termux/font.ttf" "$HOME/.termux/font.ttf.backup"
        fi

        cp "$FONT_FILE" "$HOME/.termux/font.ttf"

        echo "[+] Nerd Font installed successfully!"

        if command -v termux-reload-settings >/dev/null 2>&1; then
            termux-reload-settings
        fi

    else
        echo "[!] Font file not found."
        echo "[!] Text fallback will be used."
    fi

    rm -rf "$TEMP_DIR"

else

    echo "[!] Non-Termux system detected."
    echo "[+] Using text fallback for social icons."

fi

echo
echo "================================"
echo "       INSTALLATION DONE"
echo "================================"
echo
echo "Run your project using:"
echo "python upi_qr.py"
