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

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

GREEN = (0, 255, 100)
CYAN = (0, 220, 255)
BLUE = (0, 100, 255)

LOGO_FILES = [
    "phonepe.png",
    "googlepay.png",
    "paytm.png"
]

ANDROID_DIR = "/storage/emulated/0/Pictures/UPI_QR"

if os.path.isdir("/storage/emulated/0"):
    SAVE_DIR = ANDROID_DIR
else:
    SAVE_DIR = os.path.expanduser("~/Pictures/UPI_QR")


# ==========================================
# GRADIENT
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
# FONT LOADER
# ==========================================

def load_font(size, serif=False):

    fonts = (
        ["DejaVuSerif-Bold.ttf"]
        if serif
        else ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"]
    )

    for name in fonts:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass

    return ImageFont.load_default()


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

    title.append("\n       UPI QR CODE GENERATOR\n", style="bold white")
    title.append("              BaziGarr\n", style="bold cyan")

    console.print(Panel(title, border_style="bright_blue"))


# ==========================================
# CHECK LOGOS
# ==========================================

def check_logos():

    missing = []

    for filename in LOGO_FILES:

        path = os.path.join(BASE_DIR, filename)

        if not os.path.isfile(path):
            missing.append(filename)
            continue

        try:
            with Image.open(path) as image:
                image.verify()
        except Exception:
            missing.append(filename)

    if missing:

        console.print("\n[bold red]LOGO FILE ERROR![/bold red]")

        for filename in missing:
            console.print(f"[red]Missing/Invalid: {filename}[/red]")

        return False

    return True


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
# CREATE QR CODE
# ==========================================

def create_qr(upi_id):

    payment_data = "upi://pay?" + urlencode({
        "pa": upi_id,
        "cu": "INR"
    })

    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=16,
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

    for x in range(width):

        color = gradient(GREEN, CYAN, BLUE, width, x)

        for y in range(height):

            if min(pixels[x, y]) < 128:
                pixels[x, y] = color

    return qr, qr_image


# ==========================================
# LOAD ORIGINAL LOGOS
# ==========================================

def load_payment_logos():

    prepared = []

    # Same visible height for all logos.
    TARGET_HEIGHT = 55
    MAX_WIDTH = 210

    for filename in LOGO_FILES:

        path = os.path.join(BASE_DIR, filename)

        logo = Image.open(path).convert("RGBA")

        ratio = TARGET_HEIGHT / logo.height

        new_width = int(logo.width * ratio)

        if new_width > MAX_WIDTH:

            ratio = MAX_WIDTH / logo.width

            new_width = MAX_WIDTH
            target_height = int(logo.height * ratio)

        else:
            target_height = TARGET_HEIGHT

        logo = logo.resize(
            (new_width, target_height),
            Image.Resampling.LANCZOS
        )

        prepared.append(logo)

    return prepared


# ==========================================
# ADD LOGOS BELOW QR
# ==========================================

def add_payment_logos(canvas, logos):

    gap = 30

    total_width = (
        sum(logo.width for logo in logos)
        + gap * (len(logos) - 1)
    )

    start_x = (canvas.width - total_width) // 2

    logo_y = canvas.height - 100

    for logo in logos:

        # Center each logo vertically
        y = logo_y + (55 - logo.height) // 2

        canvas.alpha_composite(
            logo,
            (start_x, y)
        )

        start_x += logo.width + gap


# ==========================================
# FINAL IMAGE DESIGN
# ==========================================

def create_final_image(upi_id, qr_image):

    # Reference-style heading
    heading_font = load_font(76, serif=True)

    # Small UPI ID
    upi_font = load_font(27)

    # QR dimensions
    QR_TARGET_WIDTH = 940

    ratio = QR_TARGET_WIDTH / qr_image.width

    qr_height = int(qr_image.height * ratio)

    qr_image = qr_image.resize(
        (QR_TARGET_WIDTH, qr_height),
        Image.Resampling.LANCZOS
    )

    # Original logos
    logos = load_payment_logos()

    # Canvas dimensions
    canvas_width = 1220

    heading_y = 5
    upi_y = 86
    qr_y = 140

    logo_area = 115

    canvas_height = (
        qr_y
        + qr_height
        + logo_area
    )

    canvas = Image.new(
        "RGBA",
        (canvas_width, canvas_height),
        (255, 255, 255, 255)
    )

    draw = ImageDraw.Draw(canvas)

    # --------------------------------------
    # LARGE SCAN & PAY HEADING
    # --------------------------------------

    heading = "Scan & Pay"

    bbox = draw.textbbox(
        (0, 0),
        heading,
        font=heading_font
    )

    heading_width = bbox[2] - bbox[0]

    heading_x = (canvas_width - heading_width) // 2

    draw.text(
        (heading_x, heading_y),
        heading,
        font=heading_font,
        fill=(0, 0, 0)
    )

    # --------------------------------------
    # SMALL DYNAMIC UPI ID
    # --------------------------------------

    upi_text = f"UPI ID : {upi_id}"

    bbox = draw.textbbox(
        (0, 0),
        upi_text,
        font=upi_font
    )

    upi_width = bbox[2] - bbox[0]

    upi_x = (canvas_width - upi_width) // 2

    draw.text(
        (upi_x, upi_y),
        upi_text,
        font=upi_font,
        fill=(0, 0, 0)
    )

    # --------------------------------------
    # LARGE CENTERED QR
    # --------------------------------------

    qr_x = (canvas_width - QR_TARGET_WIDTH) // 2

    canvas.alpha_composite(
        qr_image.convert("RGBA"),
        (qr_x, qr_y)
    )

    # --------------------------------------
    # THREE ORIGINAL LOGOS
    # --------------------------------------

    add_payment_logos(canvas, logos)

    return canvas.convert("RGB")


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    while True:

        os.system("clear")

        banner()

        if not check_logos():

            input("\nPress Enter to exit...")
            break

        console.print("\n[bold yellow]ENTER UPI ID[/bold yellow]\n")

        upi_id = console.input(
            "[bold cyan]UPI ID : [/bold cyan]"
        ).strip()

        if not valid_upi(upi_id):

            console.print(
                "\n[bold red]INVALID UPI ID![/bold red]"
            )

            input("\nPress Enter to continue...")
            continue

        try:

            qr, qr_image = create_qr(upi_id)

            terminal_preview(qr)

            final_image = create_final_image(
                upi_id,
                qr_image
            )

            # DATE + MONTH + HOURS + MINUTES
            # Filename is NOT printed inside the QR image.

            filename = (
                f"BAZIGAR_UPI_"
                f"{datetime.now().strftime('%d_%m_%H-%M')}.png"
            )

            console.print(
                "\n[bold yellow]SAVE THIS FILE : Y/N[/bold yellow]"
            )

            choice = console.input(
                "[bold cyan]>>> [/bold cyan]"
            ).strip().lower()

            if choice == "y":

                os.makedirs(SAVE_DIR, exist_ok=True)

                save_path = os.path.join(
                    SAVE_DIR,
                    filename
                )

                final_image.save(
                    save_path,
                    format="PNG"
                )

                console.print(
                    "\n[bold green]QR CODE SAVED SUCCESSFULLY![/bold green]"
                )

                console.print(f"[cyan]FILE : {filename}[/cyan]")
                console.print(f"[cyan]LOCATION : {save_path}[/cyan]")

                console.print(
                    "[yellow]Remember: same-minute filenames can overwrite.[/yellow]"
                )

            elif choice == "n":

                console.print(
                    "\n[bold yellow]FILE NOT SAVED![/bold yellow]"
                )

            else:

                console.print(
                    "\n[bold red]INVALID CHOICE![/bold red]"
                )

        except Exception as error:

            console.print(
                f"\n[bold red]ERROR: {error}[/bold red]"
            )

        console.print("\n[bold cyan]1. Next UPI[/bold cyan]")
        console.print("[bold cyan]2. Exit[/bold cyan]")

        option = console.input(
            "\n[bold yellow]SELECT : [/bold yellow]"
        ).strip()

        if option == "1":
            continue

        elif option == "2":

            console.print(
                "\n[bold green]THANK YOU! BaziGarr[/bold green]"
            )

            break

        else:

            console.print(
                "\n[bold red]INVALID OPTION![/bold red]"
            )

            input("Press Enter to continue...")


# ==========================================
# START
# ==========================================

if __name__ == "__main__":
    main()
    
