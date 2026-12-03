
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
from rich.align import Align


console = Console()

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

GREEN = (0, 255, 100)
CYAN = (0, 220, 255)
BLUE = (0, 100, 255)

# PAYMENT LOGOS
LOGO_FILES = [
    "phonepe.png",
    "googlepay.png",
    "paytm.png"
]

# SOCIAL MEDIA LOGOS
SOCIAL_LOGO_FILES = [
    "github.png",
    "instagram.png"
]

GITHUB_USERNAME = "hckrr-bazigarr"
INSTAGRAM_USERNAME = "hckr__bazigarr"

ANDROID_DIR = "/storage/emulated/0/Pictures/UPI_QR"

if os.path.isdir("/storage/emulated/0"):
    SAVE_DIR = ANDROID_DIR
else:
    SAVE_DIR = os.path.expanduser("~/Pictures/UPI_QR")

# FINAL IMAGE SIZE
CANVAS_WIDTH = 1229
CANVAS_HEIGHT = 1229

# QR SETTINGS
QR_TARGET_WIDTH = 1070

# PAYMENT LOGO SETTINGS
LOGO_HEIGHT = 56
LOGO_GAP = 28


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

    if serif:

        font_names = [
            "Georgia-Bold.ttf",
            "DejaVuSerif-Bold.ttf",
            "NotoSerif-Bold.ttf",
            "LiberationSerif-Bold.ttf"
        ]

        font_paths = [
            "/system/fonts/NotoSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSerif-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
            "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf"
        ]

    else:

        font_names = [
            "DejaVuSans-Bold.ttf",
            "NotoSans-Bold.ttf",
            "LiberationSans-Bold.ttf"
        ]

        font_paths = [
            "/system/fonts/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
            "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
        ]

    # Check fonts beside script
    for name in font_names:

        path = os.path.join(BASE_DIR, name)

        if os.path.isfile(path):

            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass

    # Check system fonts
    for path in font_paths:

        if os.path.isfile(path):

            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass

    # Pillow font lookup
    for name in font_names:

        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass

    raise RuntimeError(
        "Required font not found. Install a serif and sans-serif font."
    )


# ==========================================
# CENTERED TEXT DRAWING
# ==========================================

def draw_centered_text(draw, text, y, font, canvas_width):

    bbox = draw.textbbox((0, 0), text, font=font)

    text_width = bbox[2] - bbox[0]

    x = (canvas_width - text_width) // 2 - bbox[0]

    draw.text(
        (x, y - bbox[1]),
        text,
        font=font,
        fill=(0, 0, 0)
    )


# ==========================================
# CHECK ALL LOGOS
# ==========================================

def check_logos():

    missing = []

    all_logos = LOGO_FILES + SOCIAL_LOGO_FILES

    for filename in all_logos:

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
            console.print(
                f"[red]Missing/Invalid: {filename}[/red]"
            )

        return False

    return True


# ==========================================
# TERMINAL PNG LOGO RENDERER
# ==========================================

def terminal_logo(filename, width=24, height=24):

    path = os.path.join(BASE_DIR, filename)

    with Image.open(path) as source:
        logo = source.convert("RGBA")

    # Preserve original aspect ratio
    logo.thumbnail(
        (width, height),
        Image.Resampling.LANCZOS
    )

    # Transparent terminal background
    image = Image.new(
        "RGBA",
        (width, height),
        (0, 0, 0, 0)
    )

    x = (width - logo.width) // 2
    y = (height - logo.height) // 2

    image.alpha_composite(logo, (x, y))

    pixels = image.load()

    rows = []

    # Two image pixels per terminal cell
    for y in range(0, height, 2):

        line = Text()

        for x in range(width):

            top = pixels[x, y]
            bottom = pixels[x, y + 1]

            top_visible = top[3] > 80
            bottom_visible = bottom[3] > 80

            if top_visible and bottom_visible:

                line.append(
                    "▀",
                    style=(
                        f"rgb({top[0]},{top[1]},{top[2]}) "
                        f"on rgb({bottom[0]},{bottom[1]},{bottom[2]})"
                    )
                )

            elif top_visible:

                line.append(
                    "▀",
                    style=f"rgb({top[0]},{top[1]},{top[2]})"
                )

            elif bottom_visible:

                line.append(
                    "▄",
                    style=f"rgb({bottom[0]},{bottom[1]},{bottom[2]})"
                )

            else:

                line.append(" ")

        rows.append(line)

    return rows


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

    # PROJECT TITLE
    # No extra BaziGarr text underneath

    title.append(
        "\n       UPI QR CODE GENERATOR\n",
        style="bold white"
    )

    # Load original social PNG logos
    github_rows = terminal_logo("github.png")
    instagram_rows = terminal_logo("instagram.png")

    center = len(github_rows) // 2

    # Developer details
    for i in range(len(github_rows)):

        line = Text()

        if i == center:
            line.append(
                "DEVELOPER - ",
                style="bold cyan"
            )
        else:
            line.append(" " * 12)

        line.append_text(github_rows[i])

        if i == center:
            line.append(
                f"  {GITHUB_USERNAME}    ",
                style="bold white"
            )
        else:
            line.append(
                " " * (len(GITHUB_USERNAME) + 6)
            )

        line.append_text(instagram_rows[i])

        if i == center:
            line.append(
                f"  {INSTAGRAM_USERNAME}",
                style="bold white"
            )

        title.append_text(line)
        title.append("\n")

    console.print(
        Panel(
            Align.center(title),
            border_style="bright_blue",
            expand=True
        )
    )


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

    console.print(
        "\n[bold cyan]UPI QR PREVIEW[/bold cyan]\n"
    )

    for y in range(0, height, 2):

        line = Text()

        for x in range(width):

            top = matrix[y][x]

            bottom = (
                matrix[y + 1][x]
                if y + 1 < height
                else False
            )

            color = gradient(
                GREEN,
                CYAN,
                BLUE,
                width,
                x
            )

            hex_color = "#{:02X}{:02X}{:02X}".format(*color)

            if top and bottom:

                line.append(
                    "▀",
                    style=f"{hex_color} on {hex_color}"
                )

            elif top:

                line.append(
                    "▀",
                    style=f"{hex_color} on #000000"
                )

            elif bottom:

                line.append(
                    "▀",
                    style=f"#000000 on {hex_color}"
                )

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

    # GREEN -> CYAN -> BLUE gradient

    for x in range(width):

        color = gradient(
            GREEN,
            CYAN,
            BLUE,
            width,
            x
        )

        for y in range(height):

            if min(pixels[x, y]) < 128:
                pixels[x, y] = color

    return qr, qr_image


# ==========================================
# TRIM LOGO EMPTY MARGINS
# ==========================================

def trim_logo(logo):

    logo = logo.convert("RGBA")

    pixels = logo.load()

    width, height = logo.size

    mask = Image.new("L", (width, height), 0)

    mask_pixels = mask.load()

    for y in range(height):

        for x in range(width):

            r, g, b, a = pixels[x, y]

            if a > 20 and (
                r < 245 or g < 245 or b < 245
            ):

                mask_pixels[x, y] = 255

    bbox = mask.getbbox()

    if bbox:
        logo = logo.crop(bbox)

    return logo


# ==========================================
# LOAD PAYMENT LOGOS
# ==========================================

def load_payment_logos():

    prepared = []

    for filename in LOGO_FILES:

        path = os.path.join(BASE_DIR, filename)

        with Image.open(path) as source:

            logo = trim_logo(source.copy())

        if logo.width <= 0 or logo.height <= 0:

            raise ValueError(
                f"Invalid logo image: {filename}"
            )

        ratio = LOGO_HEIGHT / logo.height

        new_width = max(
            1,
            int(logo.width * ratio)
        )

        logo = logo.resize(
            (new_width, LOGO_HEIGHT),
            Image.Resampling.LANCZOS
        )

        prepared.append(logo)

    return prepared


# ==========================================
# ADD PAYMENT LOGOS BELOW QR
# ==========================================

def add_payment_logos(canvas, logos):

    total_width = (
        sum(logo.width for logo in logos)
        + LOGO_GAP * (len(logos) - 1)
    )

    start_x = (
        canvas.width - total_width
    ) // 2

    logo_y = 1152

    for logo in logos:

        canvas.alpha_composite(
            logo,
            (start_x, logo_y)
        )

        start_x += logo.width + LOGO_GAP


# ==========================================
# FINAL IMAGE DESIGN
# ==========================================

def create_final_image(upi_id, qr_image):

    # FONTS

    heading_font = load_font(
        72,
        serif=True
    )

    upi_font = load_font(25)

    # RESIZE QR

    ratio = QR_TARGET_WIDTH / qr_image.width

    qr_height = int(
        qr_image.height * ratio
    )

    qr_image = qr_image.resize(
        (QR_TARGET_WIDTH, qr_height),
        Image.Resampling.LANCZOS
    )

    # LOAD PAYMENT LOGOS

    logos = load_payment_logos()

    # WHITE CANVAS

    canvas = Image.new(
        "RGBA",
        (CANVAS_WIDTH, CANVAS_HEIGHT),
        (255, 255, 255, 255)
    )

    # PLACE QR

    qr_x = (
        CANVAS_WIDTH - QR_TARGET_WIDTH
    ) // 2

    qr_y = 75

    canvas.alpha_composite(
        qr_image.convert("RGBA"),
        (qr_x, qr_y)
    )

    # DRAW TEXT

    draw = ImageDraw.Draw(canvas)

    # HEADING

    draw_centered_text(
        draw,
        "Scan & Pay",
        12,
        heading_font,
        CANVAS_WIDTH
    )

    # UPI ID

    upi_text = f"UPI ID : {upi_id}"

    draw_centered_text(
        draw,
        upi_text,
        89,
        upi_font,
        CANVAS_WIDTH
    )

    # PAYMENT LOGOS

    add_payment_logos(
        canvas,
        logos
    )

    return canvas.convert("RGB")


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    while True:

        os.system("clear")

        # CHECK LOGOS BEFORE BANNER

        if not check_logos():

            input("\nPress Enter to exit...")
            break

        banner()

        console.print(
            "\n[bold yellow]ENTER UPI ID[/bold yellow]\n"
        )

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

            # CREATE QR

            qr, qr_image = create_qr(upi_id)

            # TERMINAL PREVIEW

            terminal_preview(qr)

            # FINAL IMAGE

            final_image = create_final_image(
                upi_id,
                qr_image
            )

            # FILENAME: DATE_MONTH_HOUR-MINUTE

            filename = (
                f"BAZIGAR_UPI_"
                f"{datetime.now().strftime('%d_%m_%H-%M')}.png"
            )

            console.print(
                "\n[bold yellow]SAVE THIS FILE : [/bold yellow]"
                "[bold magenta]Y/N [/bold magenta]"
                "[bold cyan]>>> [/bold cyan]",
                end=""
            )

            choice = console.input().strip().lower()

            if choice == "y":

                os.makedirs(
                    SAVE_DIR,
                    exist_ok=True
                )

                save_path = os.path.join(
                    SAVE_DIR,
                    filename
                )

                final_image.save(
                    save_path,
                    format="PNG"
                )

                console.print(
                    "\n[bold yellow]QR CODE SAVED SUCCESSFULLY![/bold yellow]"
                )

                console.print(
                    f"[cyan]FILE : {filename}[/cyan]"
                )

                console.print(
                    f"[bold magenta]LOCATION : {save_path}[/bold magenta]"
                )

                console.print(
                    "[red]Same-minute filenames can overwrite.[/red]"
                )

            elif choice == "n":

                console.print(
                    "\n[bold magenta]FILE NOT SAVED![/bold magenta]"
                )

            else:

                console.print(
                    "\n[bold red]INVALID CHOICE![/bold red]"
                )

        except Exception as error:

            console.print(
                f"\n[bold red]ERROR: {error}[/bold red]"
            )

        # NEXT OPTIONS

        console.print(
            "\n[bold cyan]1. Next UPI[/bold cyan]"
        )

        console.print(
            "[bold red]2. Exit[/bold red]"
        )

        option = console.input(
            "\n[bold yellow]SELECT : [/bold yellow]"
        ).strip()

        if option == "1":

            continue

        elif option == "2":

            console.print(
                "\n[bold magenta]THANKS FOR USING BaziGarr UPI QR GENERETOR !![/bold magenta]"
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
    
