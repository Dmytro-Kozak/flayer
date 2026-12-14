from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUTPUT_PDF = ROOT / "hanna_kozak_flyer_A5_print_4.pdf"
FRONT_PNG = ROOT / "side1_front.png"
BACK_PNG = ROOT / "side2_back.png"
BACKGROUND_PHOTO = ASSETS / "content_4cd57e_extra.jpg"
INSTAGRAM_QR_IMAGE = ASSETS / "instagram_qr.png"
LOGO_IMAGE = ASSETS / "ak_monogram.png"

# A5 portrait at 300 dpi (rounded to whole pixels).
WIDTH, HEIGHT, DPI = 1748, 2480, 300
SAFE = 82  # 6.95 mm from each trim edge.

CREAM = "#F7F4EC"
GREEN = "#0F2A20"
GREEN_LIGHT = "#18392C"
GOLD = "#C8A96E"
TEXT = "#1B2420"
MUTED = "#665F56"
WHITE = "#FFFEFB"
PALE_GOLD = "#E8DCC5"
BORDER = "#DDD3C3"

FONT_DIR = Path(r"C:\Windows\Fonts")
FONTS = {
    "serif": FONT_DIR / "georgia.ttf",
    "serif_bold": FONT_DIR / "georgiab.ttf",
    "serif_italic": FONT_DIR / "georgiai.ttf",
    "sans": FONT_DIR / "segoeui.ttf",
    "sans_bold": FONT_DIR / "segoeuib.ttf",
}


def font(name: str, pixels: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS[name]), pixels)


def rounded_card(draw, box, fill=WHITE, outline=BORDER, radius=28, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_fitted(draw, xy, value, font_name, max_size, min_size, max_width, fill, anchor=None):
    for size in range(max_size, min_size - 1, -1):
        chosen = font(font_name, size)
        if draw.textbbox((0, 0), value, font=chosen)[2] <= max_width:
            draw.text(xy, value, font=chosen, fill=fill, anchor=anchor)
            return chosen
    raise ValueError(f"Text does not fit: {value}")


def wrap_text(draw, value, typeface, max_width):
    lines = []
    line = ""
    for word in value.split():
        candidate = f"{line} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=typeface)[2] <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_centered_tracking(draw, center_x, y, value, typeface, fill, spacing=3):
    widths = [draw.textlength(char, font=typeface) for char in value]
    total_width = sum(widths) + spacing * max(0, len(value) - 1)
    x = center_x - total_width / 2
    for char, char_width in zip(value, widths):
        draw.text((round(x), y), char, font=typeface, fill=fill)
        x += char_width + spacing


def draw_brand(draw, image, dark=True):
    fg = WHITE if dark else GREEN
    secondary = PALE_GOLD if dark else MUTED
    with Image.open(LOGO_IMAGE) as source:
        logo = source.convert("RGBA").resize((146, 146), Image.Resampling.LANCZOS)
    image.paste(logo, (SAFE, 69), logo)
    draw.text((SAFE + 184, 86), "ANNA KOZAK", font=font("serif_bold", 54), fill=fg)
    draw.text((SAFE + 186, 166), "ЕЛЕКТРОЕПИЛАЦИЯ", font=font("sans_bold", 30), fill=secondary)


def make_front():
    image = Image.new("RGB", (WIDTH, HEIGHT), CREAM)
    draw = ImageDraw.Draw(image)

    # Editorial hero with a soft emerald glow and a double champagne frame.
    hero_h = round(HEIGHT * 0.45)
    hero_base = Image.new("RGBA", (WIDTH, hero_h), GREEN)
    glow_mask = Image.new("L", (WIDTH, hero_h), 0)
    ImageDraw.Draw(glow_mask).ellipse((250, -360, WIDTH - 100, hero_h + 160), fill=82)
    glow_mask = glow_mask.filter(ImageFilter.GaussianBlur(145))
    glow = Image.new("RGBA", (WIDTH, hero_h), (60, 83, 53, 0))
    glow.putalpha(glow_mask)
    image.paste(Image.alpha_composite(hero_base, glow).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (SAFE, 34, WIDTH - SAFE, hero_h - 24),
        radius=34,
        outline=GOLD,
        width=3,
    )
    draw.rounded_rectangle(
        (SAFE + 12, 46, WIDTH - SAFE - 12, hero_h - 36),
        radius=27,
        outline="#A98249",
        width=1,
    )

    logo_size = 138
    with Image.open(LOGO_IMAGE) as source:
        logo = source.convert("RGBA").resize((logo_size, logo_size), Image.Resampling.LANCZOS)
    image.paste(logo, ((WIDTH - logo_size) // 2, 75), logo)
    draw = ImageDraw.Draw(image)
    draw.text((WIDTH // 2, 235), "ANNA KOZAK", font=font("serif_bold", 49), fill=CREAM, anchor="mt")
    draw_centered_tracking(
        draw,
        WIDTH // 2,
        302,
        "ЕЛЕКТРОЕПИЛАЦИЯ • СОФИЯ",
        font("sans_bold", 26),
        PALE_GOLD,
        spacing=3,
    )

    draw.text((WIDTH // 2, 410), "Гладка кожа", font=font("serif_bold", 111), fill=CREAM, anchor="mt")
    draw.text((WIDTH // 2, 535), "завинаги.", font=font("serif_italic", 116), fill=CREAM, anchor="mt")
    draw_centered_tracking(
        draw,
        WIDTH // 2,
        720,
        "Без бръснене. Без враснали косми. Без компромиси.",
        font("sans", 37),
        PALE_GOLD,
        spacing=0,
    )

    # The premium voucher straddles the transition from emerald to cream.
    promo_y = hero_h - 78
    promo_h = 226
    promo = (SAFE, promo_y, WIDTH - SAFE, promo_y + promo_h)
    draw.rounded_rectangle(promo, radius=30, fill=GREEN_LIGHT, outline=GOLD, width=5)
    draw.rounded_rectangle(
        (promo[0] + 9, promo[1] + 9, promo[2] - 9, promo[3] - 9),
        radius=24,
        outline="#A98249",
        width=1,
    )
    draw.text((promo[0] + 46, promo_y + 42), "−20%", font=font("serif_bold", 104), fill=CREAM)
    divider_x = promo[0] + 420
    draw.line((divider_x, promo_y + 38, divider_x, promo_y + promo_h - 38), fill=GOLD, width=2)
    draw.text((divider_x + 42, promo_y + 34), "КОЛЕДНО НАМАЛЕНИЕ", font=font("sans_bold", 32), fill=PALE_GOLD)
    draw.text((divider_x + 42, promo_y + 93), "на всички процедури", font=font("sans_bold", 41), fill=CREAM)
    draw.text((divider_x + 42, promo_y + 150), "до 31 януари", font=font("sans", 36), fill=PALE_GOLD)

    # Four benefit cards with clear title-to-explanation hierarchy.
    col_gap, row_gap = 28, 30
    card_w = (WIDTH - 2 * SAFE - col_gap) // 2
    card_h = 366
    start_y = promo_y + promo_h + 50
    benefits = [
        ("Завинаги (FDA)", "Електроепилацията е методът, признат от FDA за трайно обезкосмяване."),
        ("Всеки цвят косъм", "Работи и при светли, руси, сиви и тънки косми."),
        ("Пълна стерилност", "Еднократни стерилни сонди и медицински стандарт."),
        ("Безплатна консултация", "Индивидуален план и тест за чувствителност."),
    ]
    for index, (title, description) in enumerate(benefits):
        row, col = divmod(index, 2)
        x = SAFE + col * (card_w + col_gap)
        y = start_y + row * (card_h + row_gap)
        rounded_card(draw, (x, y, x + card_w, y + card_h), fill=WHITE, outline=PALE_GOLD, radius=25, width=2)
        draw.rounded_rectangle((x + 26, y + 34, x + 34, y + card_h - 34), radius=4, fill=GOLD)
        draw.text((x + 58, y + 46), f"0{index + 1}", font=font("serif_italic", 38), fill=GOLD)
        title_font = font("serif_bold", 40)
        draw.text((x + 58, y + 104), title, font=title_font, fill=GREEN)
        body_font = font("sans", 32)
        body_lines = wrap_text(draw, description, body_font, card_w - 116)
        if len(body_lines) > 3:
            body_font = font("sans", 29)
            body_lines = wrap_text(draw, description, body_font, card_w - 116)
        body_y = y + 174
        for line in body_lines:
            draw.text((x + 58, body_y), line, font=body_font, fill=TEXT)
            body_y += 44

    # One quiet footer line; all booking and contact details remain on the reverse.
    footer_y = start_y + 2 * card_h + row_gap + 70
    draw.line((SAFE + 240, footer_y - 22, WIDTH - SAFE - 240, footer_y - 22), fill=BORDER, width=2)
    footer = "Отстъпката важи от редовните цени • Ценоразпис и онлайн запис на гърба →"
    draw_fitted(draw, (WIDTH // 2, footer_y), footer, "sans", 31, 24, WIDTH - 2 * SAFE, GREEN, anchor="mt")
    image.save(FRONT_PNG, format="PNG", dpi=(DPI, DPI), optimize=True)
    return image


def faded_photo_background():
    base = Image.new("RGBA", (WIDTH, HEIGHT), CREAM)
    with Image.open(BACKGROUND_PHOTO) as source:
        photo = ImageOps.fit(source.convert("RGB"), (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS)
    photo.putalpha(46)  # 18% opacity over the warm cream base.
    return Image.alpha_composite(base, photo).convert("RGB")


def draw_dotted_leader(draw, x1, x2, y, color="#A79B88"):
    if x2 <= x1:
        return
    dot_step = 14
    for x in range(int(x1), int(x2), dot_step):
        draw.ellipse((x, y, x + 3, y + 3), fill=color)


def make_back():
    image = faded_photo_background()
    draw = ImageDraw.Draw(image, "RGBA")
    draw.rectangle((0, 0, WIDTH, 260), fill=GREEN)
    # Draw the monogram and wordmark directly on the same side.
    draw_brand(ImageDraw.Draw(image), image, dark=True)

    # Opaque cream reading panels preserve contrast over the faded photo.
    panel_fill = (247, 244, 236, 238)
    rounded_card(draw, (SAFE, 300, WIDTH - SAFE, 650), fill=panel_fill, radius=28)
    draw.text((SAFE + 38, 322), "ЦЕНОРАЗПИС", font=font("serif_bold", 72), fill=GREEN)
    draw.text(
        (SAFE + 40, 422),
        "Първите 15 мин — фиксирана цена, след това — поминутно (0,70 € / мин).",
        font=font("sans", 35),
        fill=TEXT,
    )
    draw.text((SAFE + 40, 478), "Минимална продължителност — 15 минути.", font=font("sans", 35), fill=TEXT)
    draw.rounded_rectangle((SAFE + 34, 548, WIDTH - SAFE - 34, 625), radius=22, fill=GREEN)
    draw.text((SAFE + 58, 564), "КОЛЕДНА ОТСТЪПКА  −20%  ДО 31 ЯНУАРИ", font=font("sans_bold", 35), fill=WHITE)

    # Price list: consistent row heights and a right-aligned price column.
    table_left, table_right = SAFE, WIDTH - SAFE
    table_top = 700
    head_h = 78
    draw.rounded_rectangle((table_left, table_top, table_right, table_top + head_h), radius=18, fill=GREEN)
    draw.text((table_left + 36, table_top + 15), "ПРОДЪЛЖИТЕЛНОСТ", font=font("sans_bold", 32), fill=WHITE)
    draw.text((table_right - 40, table_top + 15), "ЦЕНА", font=font("sans_bold", 32), fill=WHITE, anchor="ra")

    prices = [
        ("15 минути (фиксирана цена)", "15 €"),
        ("30 минути", "21 €"),
        ("1 час", "42 €"),
        ("2 часа", "84 €"),
        ("3 часа", "126 €"),
        ("4 часа", "168 €"),
    ]
    row_h = 90
    label_font = font("sans", 38)
    price_font = font("sans_bold", 40)
    for index, (duration, price) in enumerate(prices):
        top = table_top + head_h + index * row_h
        bottom = top + row_h
        fill = (255, 254, 251, 231) if index % 2 == 0 else (247, 244, 236, 224)
        draw.rounded_rectangle((table_left, top + 3, table_right, bottom - 3), radius=15, fill=fill, outline=BORDER, width=2)
        draw.text((table_left + 36, top + 20), duration, font=label_font, fill=TEXT)
        label_w = draw.textbbox((0, 0), duration, font=label_font)[2]
        price_w = draw.textbbox((0, 0), price, font=price_font)[2]
        price_x = table_right - 38 - price_w
        draw_dotted_leader(draw, table_left + 48 + label_w, price_x - 28, top + 45)
        draw.text((table_right - 38, top + 19), price, font=price_font, fill=GREEN, anchor="ra")

    notes_y = table_top + head_h + len(prices) * row_h + 18
    draw.text(
        (SAFE + 6, notes_y),
        "*Часовете са ориентировъчни за удобство; отчитането е поминутно.",
        font=font("sans", 28),
        fill=MUTED,
    )
    draw.text(
        (SAFE + 6, notes_y + 44),
        "Стерилна еднократна игла и консумативи са включени в цената.",
        font=font("sans", 28),
        fill=MUTED,
    )

    # Address and booking area.
    address_y = 1530
    rounded_card(draw, (SAFE, address_y, WIDTH - SAFE, address_y + 218), fill=panel_fill, radius=26)
    draw.text((SAFE + 34, address_y + 24), "АДРЕС НА КАБИНЕТА", font=font("sans_bold", 29), fill=GOLD)
    draw_fitted(draw, (SAFE + 34, address_y + 70), "Самостоятелен кабинет в Amanicure Academy & Salon", "sans_bold", 38, 31, WIDTH - 2 * SAFE - 70, GREEN)
    draw.text((SAFE + 34, address_y + 132), "София, ж.к. Младост 1А, ул. „Кръстю Раковски“ 510", font=font("sans", 33), fill=TEXT)

    contact_y = 1780
    rounded_card(draw, (SAFE, contact_y, WIDTH - SAFE, HEIGHT - SAFE), fill=panel_fill, radius=28)
    draw.text((SAFE + 36, contact_y + 132), "Телефон за консултация и записване", font=font("sans_bold", 30), fill=GREEN)
    draw.text((SAFE + 36, contact_y + 185), "0877 639 451", font=font("serif_bold", 62), fill=GREEN)
    draw.line((SAFE + 36, contact_y + 277, 1200, contact_y + 277), fill=BORDER, width=3)
    draw.text((SAFE + 36, contact_y + 312), "Последвайте ни в Instagram", font=font("sans_bold", 34), fill=GREEN)
    draw.text((SAFE + 36, contact_y + 364), "@elektro_epil.anna", font=font("sans_bold", 34), fill=TEXT)
    draw.text((SAFE + 36, contact_y + 414), "elektroepil.com", font=font("sans", 29), fill=MUTED)

    qr_size = 330
    with Image.open(INSTAGRAM_QR_IMAGE) as qr_source:
        qr = qr_source.convert("RGB").resize((qr_size, qr_size), Image.Resampling.LANCZOS)
    qr_x, qr_y = WIDTH - SAFE - 385, contact_y + 112
    draw.rounded_rectangle((qr_x - 14, qr_y - 14, qr_x + qr_size + 14, qr_y + qr_size + 14), radius=18, fill=WHITE, outline=BORDER, width=3)
    image.paste(qr, (qr_x, qr_y))
    draw_fitted(
        draw,
        (qr_x + qr_size // 2, qr_y + qr_size + 34),
        "Сканирайте, за да отворите профила",
        "sans_bold",
        25,
        20,
        qr_size + 55,
        GREEN,
        anchor="mt",
    )

    image.save(BACK_PNG, format="PNG", dpi=(DPI, DPI), optimize=True)
    return image


def build_pdf(front: Image.Image, back: Image.Image):
    page_w, page_h = 148 * mm, 210 * mm
    pdf = canvas.Canvas(str(OUTPUT_PDF), pagesize=(page_w, page_h), pageCompression=1)
    pdf.setTitle("Anna Kozak | Двустранен флаер A5 | Версия 4")
    pdf.setAuthor("ANNA KOZAK • ЕЛЕКТРОЕПИЛАЦИЯ")
    for page in (front, back):
        pdf.drawImage(ImageReader(page), 0, 0, width=page_w, height=page_h, preserveAspectRatio=False, mask="auto")
        pdf.showPage()
    pdf.save()


def main():
    required = (BACKGROUND_PHOTO, INSTAGRAM_QR_IMAGE, LOGO_IMAGE, *FONTS.values())
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing flyer resources:\n" + "\n".join(missing))

    front = make_front()
    back = make_back()
    build_pdf(front, back)
    print(f"Created: {FRONT_PNG}")
    print(f"Created: {BACK_PNG}")
    print(f"Created: {OUTPUT_PDF}")


if __name__ == "__main__":
    main()
