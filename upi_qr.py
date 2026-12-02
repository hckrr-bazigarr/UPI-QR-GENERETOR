
import os
import re
from datetime import datetime
from urllib.parse import urlencode

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer

from PIL import Image, ImageDraw, ImageFont
from rich.console import Console
from rich.text import Text
from rich.panel import Panel

console = Console()

GREEN = (0, 255, 100)
CYAN = (0, 220, 255)
BLUE = (0, 100, 255)

# SAVE DIRECTORY
ANDROID_DIR = "/storage/emulated/0/Pictures/UPI_QR"

if os.path.isdir("/storage/emulated/0") and os.access(
    "/storage/emulated/0", os.W_OK
):
    SAVE_DIR = ANDROID_DIR
else:
    SAVE_DIR = os.path.expanduser("~/Pictures/UPI_QR")


# ==========================================
# GRADIENT FUNCTION
# ==========================================

def gradient(start, middle, end, total, position):

    if total <= 1:
        return start

    midpoint = (total - 1) / 2

    if position <= midpoint:
        ratio = position / midpoint if midpoint else 0
        first, second = start, middle
    else:
        ratio = (position - midpoint) / midpoint
        first, second = middle, end

    return tuple(
        int(first[i] + (second[i] - first[i]) * ratio)
        for i in range(3)
    )


# ==========================================
# BANNER
# ==========================================

def banner():

    title = Text()

    title.append(
        "██████╗  █████╗ ███████╗██╗ ██████╗  █████╗ ██████╗ ██████╗\n",
        style="bold green"
    )
    title.append(
        "██╔══██╗██╔══██╗╚══███╔╝██║██╔════╝ ██╔══██╗██╔══██╗██╔══██╗\n",
        style="bold cyan"
    )
    title.append(
        "██████╔╝███████║  ███╔╝ ██║██║  ███╗███████║██████╔╝██████╔╝\n",
        style="bold blue"
    )
    title.append(
        "██╔══██╗██╔══██║ ███╔╝  ██║██║   ██║██╔══██║██╔══██╗██╔══██╗\n",
        style="bold green"
    )
    title.append(
        "██████╔╝██║  ██║███████╗██║╚██████╔╝██║  ██║██║  ██║██║  ██║\n",
        style="bold cyan"
    )
    title.append(
        "╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝\n",
        style="bold blue"
    )

    title.append("\n       UPI QR CODE GENERATOR\n", style="bold bright_white")
    title.append("              BaziGarr\n", style="bold cyan")

    console.print(Panel(title, border_style="bright_blue"))


# ==========================================
# UPI VALIDATION
# ==========================================

def valid_upi(upi_id):

    pattern = r"^[a-zA-Z0-9._-]{2,256}@[a-zA-Z0-9.-]{2,64}$"

    return re.fullmatch(pattern, upi_id) is not None


# ==========================================
# TERMINAL QR PREVIEW
# ==========================================

def terminal_preview(qr):

    matrix = qr.get_matrix()

    height = len(matrix)
    width = len(matrix[0])

    console.print("\n[bold cyan]UPI QR PREVIEW[/bold cyan]\n")

    for y in range(0, height, 2):

        line = Text()

        for x in range(width):

            top = matrix[y][x]

            bottom = (
                matrix[y + 1][x]
                if y + 1 < height
                else False
            )

            color = gradient(GREEN, CYAN, BLUE, width, x)
            hex_color = "#{:02X}{:02X}{:02X}".format(*color)

            if top and bottom:
                line.append("▀", style=f"{hex_color} on {hex_color}")
            elif top:
                line.append("▀", style=f"{hex_color} on #000000")
            elif bottom:
                line.append("▀", style=f"#000000 on {hex_color}")
            else:
                line.append(" ")

        console.print(line, soft_wrap=False)


# ==========================================
# CREATE QR IMAGE
# ==========================================

def create_qr(upi_id):

    payment_data = "upi://pay?" + urlencode({
        "pa": upi_id,
        "cu": "INR"
    })

    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=12,
        border=4
    )

    qr.add_data(payment_data)
    qr.make(fit=True)

    qr_image = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer()
    ).convert("RGB")

    pixels = qr_image.load()
    width, height = qr_image.size

    # APPLY GRADIENT
    for x in range(width):

        color = gradient(GREEN, CYAN, BLUE, width, x)

        for y in range(height):

            if min(pixels[x, y]) < 128:
                pixels[x, y] = color

    # ======================================
    # FILENAME: DATE_MONTH_HOUR_MINUTE
    # ======================================

    filename = f"BAZIGAR_UPI_{datetime.now().strftime('%d_%m_%H-%M')}.png"

    # ======================================
    # ADD FILENAME CAPTION
    # ======================================

    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 22)
    except OSError:
        font = ImageFont.load_default()

    padding = 20
    caption_height = 55

    final_image = Image.new(
        "RGB",
        (width + padding * 2, height + caption_height + padding),
        "white"
    )

    final_image.paste(qr_image, (padding, padding))

    draw = ImageDraw.Draw(final_image)

    bbox = draw.textbbox((0, 0), filename, font=font)
    text_width = bbox[2] - bbox[0]

    text_x = (final_image.width - text_width) // 2
    text_y = height + padding + 12

    for character in filename:

        color = gradient(
            GREEN,
            CYAN,
            BLUE,
            len(filename),
            len(filename) - len(filename)
        )

        draw.text(
            (text_x, text_y),
            character,
            font=font,
            fill=color
        )

        char_width = draw.textbbox(
            (0, 0), character, font=font
        )[2]

        text_x += char_width

    return qr, final_image, filename


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    while True:

        os.system("clear")
        banner()

        console.print("[bold yellow]ENTER UPI ID[/bold yellow]\n")

        upi_id = console.input("[bold cyan]UPI ID : [/bold cyan]").strip()

        if not valid_upi(upi_id):

            console.print("\n[bold red]INVALID UPI ID![/bold red]")
            input("\nPress Enter to continue...")
            continue

        try:

            qr, final_image, filename = create_qr(upi_id)

            terminal_preview(qr)

            console.print(
                "\n[bold yellow]SAVE THIS FILE : Y/N[/bold yellow]"
            )

            choice = console.input("[bold cyan]>>> [/bold cyan]").strip().lower()

            if choice == "y":

                os.makedirs(SAVE_DIR, exist_ok=True)

                save_path = os.path.join(SAVE_DIR, filename)

                final_image.save(save_path, format="PNG")

                console.print(
                    "\n[bold green]QR CODE SAVED SUCCESSFULLY![/bold green]"
                )

                console.print(f"[cyan]FILE : {filename}[/cyan]")
                console.print(f"[cyan]LOCATION : {save_path}[/cyan]")

            elif choice == "n":

                console.print(
                    "\n[bold yellow]FILE NOT SAVED![/bold yellow]"
                )

            else:

                console.print(
                    "\n[bold red]INVALID CHOICE![/bold red]"
                )

        except Exception as error:

            console.print(f"\n[bold red]ERROR: {error}[/bold red]")

        console.print("\n[bold cyan]1. Next UPI[/bold cyan]")
        console.print("[bold cyan]2. Exit[/bold cyan]")

        option = console.input("\n[bold yellow]SELECT : [/bold yellow]").strip()

        if option == "1":
            continue

        elif option == "2":
            console.print("\n[bold red]THANKS FOR USING BaziGarr UPI QR GENERATOR ![/bold red]")
            break

        else:
            console.print("\n[bold red]INVALID OPTION![/bold red]")
            input("Press Enter to continue...")


# ==========================================
# START
# ==========================================

if __name__ == "__main__":
    main()
            
