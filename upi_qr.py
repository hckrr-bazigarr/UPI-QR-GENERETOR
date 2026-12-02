
#!/usr/bin/env python3

# ============================================================
#              BAZIGARR UPI QR GENERATOR
#              Author   : BaziGarr
#              Platform: Termux / Kali Linux
# ============================================================

import os
import re
import sys
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode
from datetime import datetime

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer

from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.prompt import Prompt

# ---------------- CONSOLE ----------------

console = Console()

# ---------------- COLORS ----------------

GREEN = (0, 255, 100)
CYAN = (0, 220, 255)
BLUE = (0, 100, 255)

# ---------------- SAVE DIRECTORY ----------------

ANDROID_DIR = "/storage/emulated/0/Pictures/UPI_QR"
LINUX_DIR = os.path.expanduser("~/Pictures/UPI_QR")

if os.path.isdir("/storage/emulated/0"):
    SAVE_DIR = ANDROID_DIR
else:
    SAVE_DIR = LINUX_DIR


# ---------------- GRADIENT FUNCTION ----------------

def gradient(start, middle, end, width, x):

    midpoint = width // 2

    if x <= midpoint:
        ratio = x / max(midpoint, 1)

        return tuple(
            int(start[i] + (middle[i] - start[i]) * ratio)
            for i in range(3)
        )

    ratio = (x - midpoint) / max(width - midpoint, 1)

    return tuple(
        int(middle[i] + (end[i] - middle[i]) * ratio)
        for i in range(3)
    )


# ---------------- BANNER ----------------

def banner():

    console.clear()

    title = Text()

    title.append(
        "██████╗  █████╗ ███████╗██╗\n",
        style="bold green"
    )

    title.append(
        "██╔══██╗██╔══██╗╚══███╔╝██║\n",
        style="bold cyan"
    )

    title.append(
        "██████╔╝███████║  ███╔╝ ██║\n",
        style="bold blue"
    )

    title.append(
        "██╔══██╗██╔══██║ ███╔╝  ██║\n",
        style="bold green"
    )

    title.append(
        "██████╔╝██║  ██║███████╗██║\n",
        style="bold cyan"
    )

    title.append(
        "╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝\n\n",
        style="bold blue"
    )

    title.append(
        "       UPI QR GENERATOR\n",
        style="bold cyan"
    )

    title.append(
        "           BaziGarr\n",
        style="bold green"
    )

    title.append(
        "   W E L C O M E   B A C K !",
        style="bold blue"
    )

    console.print(
        Panel(title, border_style="cyan")
    )


# ---------------- UPI VALIDATION ----------------

def validate_upi(upi_id):

    pattern = (
        r"^[a-zA-Z0-9._-]{2,256}"
        r"@[a-zA-Z0-9.-]{2,64}$"
    )

    return bool(re.fullmatch(pattern, upi_id))


# ---------------- AMOUNT VALIDATION ----------------

def validate_amount(amount):

    if not amount:
        return None

    try:
        value = Decimal(amount)

        if not value.is_finite() or value <= 0:
            return None

        if value.as_tuple().exponent < -2:
            return None

        return value.quantize(Decimal("0.01"))

    except InvalidOperation:
        return None


# ---------------- CREATE UPI LINK ----------------

def create_upi_link(upi_id, payee_name, amount, note):

    params = {
        "pa": upi_id,
        "pn": payee_name,
        "cu": "INR"
    }

    if amount is not None:
        params["am"] = str(amount)

    if note:
        params["tn"] = note

    return "upi://pay?" + urlencode(params)


# ---------------- QR GENERATOR ----------------

def generate_qr(upi_id, payee_name, amount, note):

    upi_link = create_upi_link(
        upi_id,
        payee_name,
        amount,
        note
    )

    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=12,
        border=4
    )

    qr.add_data(upi_link)
    qr.make(fit=True)

    # Rounded QR modules; no unsupported eye_drawer import.
    image = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        fill_color="black",
        back_color="white"
    ).convert("RGB")

    # Apply GREEN -> CYAN -> BLUE gradient.
    width, height = image.size
    pixels = image.load()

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

    # Create save directory.
    os.makedirs(SAVE_DIR, exist_ok=True)

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        payee_name
    ).strip("_") or "UPI"

    filename = (
        f"{safe_name}_UPI_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    )

    filepath = os.path.join(SAVE_DIR, filename)

    image.save(filepath)

    return image, filepath, upi_link, qr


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


# ---------------- INPUT DETAILS ----------------

def get_details():

    while True:

        upi_id = Prompt.ask(
            "[cyan]UPI ID[/cyan]"
        ).strip()

        if validate_upi(upi_id):
            break

        console.print(
            "[bold red]Invalid UPI ID format![/bold red]"
        )

    while True:

        payee_name = Prompt.ask(
            "[cyan]Payee Name[/cyan]"
        ).strip()

        if payee_name:
            break

        console.print(
            "[bold red]Payee name cannot be empty![/bold red]"
        )

    while True:

        amount_input = Prompt.ask(
            "[cyan]Amount (INR) - Optional[/cyan]",
            default=""
        ).strip()

        amount = validate_amount(amount_input)

        if not amount_input or amount is not None:
            break

        console.print(
            "[bold red]Invalid amount! Enter a positive amount with up to 2 decimals.[/bold red]"
        )

    note = Prompt.ask(
        "[cyan]Payment Note - Optional[/cyan]",
        default=""
    ).strip()

    return upi_id, payee_name, amount, note


# ---------------- MAIN PROGRAM ----------------

def main():

    while True:

        banner()

        console.print(
            "\n[bold green]ENTER UPI DETAILS[/bold green]\n"
        )

        upi_id, payee_name, amount, note = get_details()

        try:

            image, filepath, upi_link, qr = generate_qr(
                upi_id,
                payee_name,
                amount,
                note
            )

            console.print(
                "\n[bold green]UPI QR GENERATED SUCCESSFULLY![/bold green]"
            )

            terminal_preview(qr)

            amount_text = (
                f"₹{amount}"
                if amount is not None
                else "Any amount"
            )

            console.print(
                Panel(
                    f"[green]Payee:[/green] {payee_name}\n"
                    f"[cyan]UPI ID:[/cyan] {upi_id}\n"
                    f"[blue]Amount:[/blue] {amount_text}\n"
                    f"[cyan]Note:[/cyan] {note or 'None'}\n\n"
                    f"[green]Saved:[/green] {filepath}",
                    title="BAZIGARR UPI QR",
                    border_style="cyan"
                )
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
        
