
#!/usr/bin/env python3

# ============================================================
#              BAZIGARR UPI QR GENERATOR
#              Author   : BaziGarr
#              Platform: Termux / Kali Linux
# ============================================================

import os
import re
import sys
from urllib.parse import urlencode
from datetime import datetime

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer

from PIL import Image, ImageDraw, ImageFont

from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()

# ---------------- CONFIGURATION ----------------

GREEN = (0, 255, 100)
CYAN = (0, 220, 255)
BLUE = (0, 100, 255)

ANDROID_DIR = "/storage/emulated/0/Pictures/UPI_QR"
LINUX_DIR = os.path.expanduser("~/Pictures/UPI_QR")

SAVE_DIR = (
    ANDROID_DIR
    if os.path.isdir("/storage/emulated/0")
    else LINUX_DIR
)


# ---------------- GRADIENT ----------------

def gradient(start, middle, end, width, x):

    midpoint = width // 2

    if x <= midpoint:
        ratio = x / max(midpoint, 1)
        first, second = start, middle
    else:
        ratio = (x - midpoint) / max(width - midpoint, 1)
        first, second = middle, end

    return tuple(
        int(first[i] + (second[i] - first[i]) * ratio)
        for i in range(3)
    )


# ---------------- BAZIGARR BANNER ----------------

def banner():

    console.clear()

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
        "╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝\n\n",
        style="bold blue"
    )

    title.append(
        "                 UPI QR GENERATOR\n",
        style="bold cyan"
    )

    title.append(
        "                     BaziGarr\n",
        style="bold green"
    )

    title.append(
        "          W E L C O M E   B A C K !",
        style="bold blue"
    )

    console.print(
        Panel(title, border_style="cyan")
    )


# ---------------- UPI VALIDATION ----------------

def validate_upi(upi):

    pattern = (
        r"^[a-zA-Z0-9._-]{2,256}"
        r"@[a-zA-Z0-9.-]{2,64}$"
    )

    return bool(re.fullmatch(pattern, upi))


# ---------------- CREATE UPI LINK ----------------

def create_upi_link(receiver_name, upi_id):

    params = {
        "pa": upi_id,
        "pn": receiver_name,
        "cu": "INR"
    }

    return "upi://pay?" + urlencode(params)


# ---------------- QR GENERATOR ----------------

def generate_qr(receiver_name, upi_id):

    upi_link = create_upi_link(
        receiver_name,
        upi_id
    )

    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=12,
        border=4
    )

    qr.add_data(upi_link)
    qr.make(fit=True)

    image = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        fill_color="black",
        back_color="white"
    ).convert("RGB")

    width, height = image.size
    pixels = image.load()

    # GREEN -> CYAN -> BLUE GRADIENT

    for x in range(width):

        color = gradient(
            GREEN,
            CYAN,
            BLUE,
            width,
            x
        )

        for y in range(height):

            if pixels[x, y] != (255, 255, 255):
                pixels[x, y] = color

    return image, qr


# ---------------- FONT LOADER ----------------

def get_font(size):

    font_paths = [
        "/system/fonts/Roboto-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]

    for path in font_paths:

        if os.path.exists(path):

            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass

    return ImageFont.load_default()


# ---------------- FILENAME CAPTION ----------------

def add_caption(image, filename):

    width, height = image.size
    caption_height = 100

    final_image = Image.new(
        "RGB",
        (width, height + caption_height),
        "white"
    )

    final_image.paste(image, (0, 0))

    draw = ImageDraw.Draw(final_image)
    font = get_font(28)

    bbox = draw.textbbox(
        (0, 0),
        filename,
        font=font
    )

    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = max((width - text_width) // 2, 5)

    y = (
        height
        + (caption_height - text_height) // 2
        - bbox[1]
    )

    mask = Image.new(
        "L",
        (width, caption_height),
        0
    )

    mask_draw = ImageDraw.Draw(mask)

    mask_draw.text(
        (x, y - height),
        filename,
        font=font,
        fill=255
    )

    gradient_image = Image.new(
        "RGB",
        (width, caption_height),
        "white"
    )

    gradient_pixels = gradient_image.load()

    for px in range(width):

        color = gradient(
            GREEN,
            CYAN,
            BLUE,
            width,
            px
        )

        for py in range(caption_height):

            if mask.getpixel((px, py)):
                gradient_pixels[px, py] = color

    final_image.paste(
        gradient_image,
        (0, height),
        mask
    )

    return final_image


# ---------------- TERMINAL QR PREVIEW ----------------

def terminal_preview(qr):

    matrix = qr.get_matrix()
    width = len(matrix)

    console.print(
        "\n[bold cyan]UPI QR PREVIEW[/bold cyan]\n"
    )

    for row in matrix:

        line = Text()

        for x, module in enumerate(row):

            if module:

                color = gradient(
                    GREEN,
                    CYAN,
                    BLUE,
                    width,
                    x
                )

                hex_color = "#{:02X}{:02X}{:02X}".format(
                    *color
                )

                line.append(
                    "██",
                    style=f"bold {hex_color}"
                )

            else:

                line.append("  ")

        console.print(line, soft_wrap=True)


# ---------------- MAIN PROGRAM ----------------

def main():

    while True:

        banner()

        console.print(
            "\n[bold green]ENTER UPI DETAILS[/bold green]\n"
        )

        # RECEIVER NAME

        while True:

            receiver_name = Prompt.ask(
                "[bold cyan]RECEIVER NAME[/bold cyan]"
            ).strip()

            if receiver_name:
                break

            console.print(
                "[bold red]Receiver name cannot be empty![/bold red]"
            )

        # UPI ID

        while True:

            upi_id = Prompt.ask(
                "[bold cyan]UPI ID[/bold cyan]"
            ).strip()

            if validate_upi(upi_id):
                break

            console.print(
                "[bold red]Invalid UPI ID format![/bold red]"
            )

        try:

            image, qr = generate_qr(
                receiver_name,
                upi_id
            )

            console.print(
                "\n[bold green]UPI QR GENERATED SUCCESSFULLY![/bold green]"
            )

            terminal_preview(qr)

            safe_name = re.sub(
                r"[^a-zA-Z0-9_-]+",
                "_",
                receiver_name
            ).strip("_") or "UPI"

            filename = (
                f"{safe_name}_UPI_"
                f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )

            final_image = add_caption(
                image,
                filename
            )

            # SAVE IMAGE PROMPT

            console.print()

            save_choice = Prompt.ask(
                "[bold cyan]SAVE THIS IMAGE[/bold cyan]",
                choices=["y", "n"],
                case_sensitive=False,
                default="y"
            ).lower()

            if save_choice == "y":

                os.makedirs(
                    SAVE_DIR,
                    exist_ok=True
                )

                filepath = os.path.join(
                    SAVE_DIR,
                    filename
                )

                final_image.save(
                    filepath,
                    format="PNG"
                )

                console.print(
                    "\n[bold green]IMAGE SAVED SUCCESSFULLY![/bold green]"
                )

                console.print(
                    f"[cyan]Location: {filepath}[/cyan]"
                )

            else:

                console.print(
                    "\n[bold yellow]IMAGE NOT SAVED![/bold yellow]"
                )

        except Exception as error:

            console.print(
                f"\n[bold red]ERROR: {error}[/bold red]"
            )

        console.print(
            "\n[bold cyan]1.[/bold cyan] Next UPI"
        )

        console.print(
            "[bold cyan]2.[/bold cyan] Exit"
        )

        choice = Prompt.ask(
            "\n[green]Choose[/green]",
            choices=["1", "2"],
            default="1"
        )

        if choice == "2":

            console.print(
                "\n[bold green]THANK YOU FOR USING BAZIGARR![/bold green]"
            )

            break


# ---------------- START ----------------

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:

        console.print(
            "\n[bold red]Program closed.[/bold red]"
        )

        sys.exit(0)
        
