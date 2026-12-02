#!/usr/bin/env python3

# ============================================================
#             BAZIGARR UPI QR GENERATOR
#             Author : BaziGarr
#             Platform : Termux / Kali Linux
# ============================================================

import os
import sys
import re
from urllib.parse import urlencode
from datetime import datetime

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer
from qrcode.image.styles.eyedrawers import SquareEyeDrawer

from PIL import Image
from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()

# ---------------- CONFIGURATION ----------------

SAVE_DIR = "/storage/emulated/0/Pictures/UPI_QR"

GREEN = (0, 255, 100)
CYAN = (0, 220, 255)
BLUE = (0, 100, 255)

# ---------------- GRADIENT ----------------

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
    title.append("██████╗  █████╗ ███████╗██╗\n", style="bold green")
    title.append("██╔══██╗██╔══██╗╚══███╔╝██║\n", style="bold cyan")
    title.append("██████╔╝███████║  ███╔╝ ██║\n", style="bold blue")
    title.append("██╔══██╗██╔══██║ ███╔╝  ██║\n", style="bold green")
    title.append("██████╔╝██║  ██║███████╗██║\n", style="bold cyan")
    title.append("╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝\n\n", style="bold blue")
    title.append("       UPI QR GENERATOR\n", style="bold cyan")
    title.append("           BaziGarr\n", style="bold green")
    title.append("   W E L C O M E   B A C K !", style="bold blue")

    console.print(Panel(title, border_style="cyan"))


# ---------------- UPI VALIDATION ----------------

def validate_upi(upi_id):
    pattern = r"^[a-zA-Z0-9._-]{2,256}@[a-zA-Z0-9.-]{2,64}$"
    return bool(re.fullmatch(pattern, upi_id))


# ---------------- QR GENERATOR ----------------

def generate_qr(upi_id, payee_name, amount, note):

    params = {
        "pa": upi_id,
        "pn": payee_name,
        "cu": "INR"
    }

    if amount:
        params["am"] = f"{float(amount):.2f}"
        params["mam"] = "0"

    if note:
        params["tn"] = note

    upi_link = "upi://pay?" + urlencode(params)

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
        eye_drawer=SquareEyeDrawer(),
        fill_color="black",
        back_color="white"
    ).convert("RGB")

    pixels = image.load()
    width, height = image.size

    # Apply GREEN -> CYAN -> BLUE gradient
    for x in range(width):
        color = gradient(GREEN, CYAN, BLUE, width, x)

        for y in range(height):
            if pixels[x, y] != (255, 255, 255):
                pixels[x, y] = color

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

    console.print("\n[bold cyan]UPI QR PREVIEW[/bold cyan]\n")

    for row in matrix:
        line = Text()

        for x, module in enumerate(row):
            if module:
                color = gradient(GREEN, CYAN, BLUE, width, x)
                hex_color = "#{:02X}{:02X}{:02X}".format(*color)
                line.append("██", style=f"bold {hex_color}")
            else:
                line.append("  ")

        console.print(line, soft_wrap=False)


# ---------------- MAIN PROGRAM ----------------

def main():

    while True:
        banner()

        console.print("\n[bold green]ENTER UPI DETAILS[/bold green]\n")

        upi_id = Prompt.ask("[cyan]UPI ID[/cyan]").strip()

        if not validate_upi(upi_id):
            console.print(
                "\n[bold red]Invalid UPI ID format![/bold red]"
            )
            Prompt.ask("\nPress Enter to continue")
            continue

        payee_name = Prompt.ask(
            "[cyan]Payee Name[/cyan]"
        ).strip()

        if not payee_name:
            console.print("[red]Payee name cannot be empty![/red]")
            Prompt.ask("\nPress Enter to continue")
            continue

        amount = Prompt.ask(
            "[cyan]Amount (INR) - Optional[/cyan]",
            default=""
        ).strip()

        if amount:
            try:
                if not re.fullmatch(r"\d+(?:\.\d{1,2})?", amount):
                    raise ValueError
                if float(amount) <= 0:
                    raise ValueError
            except ValueError:
                console.print("[bold red]Invalid amount![/bold red]")
                Prompt.ask("\nPress Enter to continue")
                continue

        note = Prompt.ask(
            "[cyan]Payment Note - Optional[/cyan]",
            default=""
        ).strip()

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

            console.print(
                Panel(
                    f"[green]Payee:[/green] {payee_name}\n"
                    f"[cyan]UPI ID:[/cyan] {upi_id}\n"
                    f"[blue]Amount:[/blue] "
                    f"{'₹' + amount if amount else 'Any amount'}\n\n"
                    f"[green]Saved:[/green] {filepath}",
                    title="BaziGarr UPI QR",
                    border_style="cyan"
                )
            )

        except Exception as error:
            console.print(f"\n[bold red]Error: {error}[/bold red]")

        console.print("\n[bold cyan]1.[/bold cyan] Next UPI")
        console.print("[bold cyan]2.[/bold cyan] Exit")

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


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[bold red]Program closed.[/bold red]")
        sys.exit(0)
