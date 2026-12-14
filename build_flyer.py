from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


FLYER_DIR = Path(__file__).resolve().parent
OUT = FLYER_DIR / "hanna_kozak_flyer_A5_print.pdf"
QR_IMAGE = FLYER_DIR / "assets" / "booking_qr.png"
LOGO_IMAGE = FLYER_DIR.parent / "favicon" / "android-chrome-192x192.png"
PORTRAIT_IMAGE = FLYER_DIR / "assets" / "site-specialist.avif"
FONT_DIR = Path(r"C:\Windows\Fonts")

pdfmetrics.registerFont(TTFont("Georgia", str(FONT_DIR / "georgia.ttf")))
pdfmetrics.registerFont(TTFont("Georgia-Bold", str(FONT_DIR / "georgiab.ttf")))
pdfmetrics.registerFont(TTFont("Georgia-Italic", str(FONT_DIR / "georgiai.ttf")))
pdfmetrics.registerFont(TTFont("Segoe", str(FONT_DIR / "segoeui.ttf")))
pdfmetrics.registerFont(TTFont("Segoe-Bold", str(FONT_DIR / "segoeuib.ttf")))

MM = 72 / 25.4
BLEED = 3 * MM
TRIM_W, TRIM_H = 148 * MM, 210 * MM
PAGE_W, PAGE_H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED
X0 = Y0 = BLEED

GREEN = HexColor("#1F3A33")
GREEN_SOFT = HexColor("#29483F")
GOLD = HexColor("#C5A059")
CREAM = HexColor("#FAF7F2")
BLUSH_LIGHT = HexColor("#E8D5CE")
TEXT = HexColor("#28251F")
MUTED = HexColor("#5C544D")
TABLE_HEAD = HexColor("#EAE3D7")
ROW_BORDER = HexColor("#E8DFD3")


def text(c, x, y, value, font="Segoe", size=8, color=TEXT):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x, y, value)


def centered(c, x, y, value, font="Segoe", size=8, color=TEXT):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawCentredString(x, y, value)


def right(c, x, y, value, font="Segoe", size=8, color=TEXT):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawRightString(x, y, value)


def crop_marks(c):
    c.saveState()
    c.setStrokeColor(HexColor("#333333"))
    c.setLineWidth(0.35)
    for x in (X0, X0 + TRIM_W):
        for y in (Y0, Y0 + TRIM_H):
            sx = 1 if x == X0 else -1
            sy = 1 if y == Y0 else -1
            c.line(x + sx * 0.7 * MM, y, x + sx * 2.5 * MM, y)
            c.line(x, y + sy * 0.7 * MM, x, y + sy * 2.5 * MM)
    c.restoreState()


def page_base(c, color=CREAM):
    c.setFillColor(color)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)


def draw_header(c, left):
    header_h = 27 * MM
    c.setFillColor(GREEN)
    c.rect(0, PAGE_H - header_h, PAGE_W, header_h, stroke=0, fill=1)

    logo_size = 14 * MM
    logo_y = PAGE_H - BLEED - 18.5 * MM
    with Image.open(LOGO_IMAGE) as logo:
        c.drawImage(
            ImageReader(logo.convert("RGBA")),
            left,
            logo_y,
            width=logo_size,
            height=logo_size,
            mask="auto",
        )

    name_x = left + logo_size + 4 * MM
    text(c, name_x, logo_y + 8 * MM, "ANNA KOZAK", "Georgia-Bold", 11.5, white)
    text(c, name_x, logo_y + 2.8 * MM, "• ЕЛЕКТРОЕПИЛАЦИЯ", "Segoe-Bold", 7.3, BLUSH_LIGHT)


def draw_cover_photo(c, image_path, x, y, width, height, radius=2.5 * MM):
    with Image.open(image_path) as image:
        image = image.convert("RGB")
        image_w, image_h = image.size
        image_aspect = image_w / image_h
        box_aspect = width / height
        if image_aspect > box_aspect:
            draw_h = height
            draw_w = draw_h * image_aspect
        else:
            draw_w = width
            draw_h = draw_w / image_aspect
        draw_x = x + (width - draw_w) / 2
        draw_y = y + (height - draw_h) / 2

        c.saveState()
        clip = c.beginPath()
        clip.roundRect(x, y, width, height, radius)
        c.clipPath(clip, stroke=0, fill=0)
        c.drawImage(ImageReader(image), draw_x, draw_y, width=draw_w, height=draw_h)
        c.restoreState()
        c.setStrokeColor(ROW_BORDER)
        c.setLineWidth(0.7)
        c.roundRect(x, y, width, height, radius, stroke=1, fill=0)


def draw_promo_card(c, left, content_w, y):
    height = 33 * MM
    c.setFillColor(GREEN_SOFT)
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.8)
    c.roundRect(left, y, content_w, height, 2.7 * MM, stroke=1, fill=1)
    text(c, left + 6 * MM, y + 21.5 * MM, "КОЛЕДНО НАМАЛЕНИЕ", "Segoe-Bold", 7.2, BLUSH_LIGHT)
    text(c, left + 6 * MM, y + 7 * MM, "−20%", "Georgia-Bold", 21, white)
    text(c, left + 33 * MM, y + 16 * MM, "От редовните цени на гърба", "Segoe-Bold", 8, white)
    text(c, left + 33 * MM, y + 9 * MM, "Валидно до 31 декември", "Segoe", 7.2, BLUSH_LIGHT)


def draw_front(c, left, right_edge):
    page_base(c)
    content_w = right_edge - left
    draw_header(c, left)

    photo_w = 49 * MM
    photo_h = 77 * MM
    photo_x = right_edge - photo_w
    photo_y = Y0 + 101 * MM
    draw_cover_photo(c, PORTRAIT_IMAGE, photo_x, photo_y, photo_w, photo_h)

    text(c, left, Y0 + 166 * MM, "Гладка кожа", "Georgia-Bold", 21, GREEN)
    text(c, left, Y0 + 155 * MM, "завинаги.", "Georgia-Italic", 22, GOLD)
    text(c, left, Y0 + 146.5 * MM, "Повече свобода всеки ден.", "Georgia-Bold", 9.2, GREEN)
    text(c, left, Y0 + 135 * MM, "Електроепилация за всеки", "Segoe", 7.8, MUTED)
    text(c, left, Y0 + 129.5 * MM, "цвят косъм, включително", "Segoe", 7.8, TEXT)
    text(c, left, Y0 + 124 * MM, "светли и тънки косми.", "Segoe-Bold", 7.8, GREEN)

    sterile_y = Y0 + 82 * MM
    c.setFillColor(white)
    c.setStrokeColor(ROW_BORDER)
    c.setLineWidth(0.55)
    c.roundRect(left, sterile_y, content_w, 13 * MM, 2.2 * MM, stroke=1, fill=1)
    c.setFillColor(GOLD)
    c.circle(left + 5.2 * MM, sterile_y + 6.5 * MM, 1.4 * MM, stroke=0, fill=1)
    text(c, left + 10 * MM, sterile_y + 7.7 * MM, "СТЕРИЛНОСТ", "Segoe-Bold", 6.5, GOLD)
    text(c, left + 10 * MM, sterile_y + 3.2 * MM, "Стерилна еднократна игла и консумативи", "Segoe-Bold", 7.7, GREEN)

    consult_y = Y0 + 62 * MM
    c.setFillColor(BLUSH_LIGHT)
    c.roundRect(left, consult_y, content_w, 14 * MM, 2.2 * MM, stroke=0, fill=1)
    centered(c, PAGE_W / 2, consult_y + 4.7 * MM, "БЕЗПЛАТНА КОНСУЛТАЦИЯ", "Georgia-Bold", 10, GREEN)

    draw_promo_card(c, left, content_w, Y0 + 18 * MM)

    crop_marks(c)
    c.showPage()


def draw_price_table(c, left, right_edge, y):
    content_w = right_edge - left
    head_h = 7.4 * MM
    c.setFillColor(TABLE_HEAD)
    c.roundRect(left, y - head_h, content_w, head_h, 1.4 * MM, stroke=0, fill=1)
    text(c, left + 4 * MM, y - 4.8 * MM, "ВРЕМЕТРАЕНЕ", "Segoe-Bold", 7.1, GREEN)
    right(c, right_edge - 4 * MM, y - 4.8 * MM, "ЦЕНА", "Segoe-Bold", 7.1, GREEN)

    prices = [
        ("15 минути (фиксирана цена)", "15 €"),
        ("30 минути", "21 €"),
        ("1 час", "42 €"),
        ("2 часа", "84 €"),
        ("3 часа", "126 €"),
        ("4 часа", "168 €"),
    ]
    row_h = 7.5 * MM
    row_y = y - head_h - row_h
    for index, (duration, price) in enumerate(prices):
        if index % 2 == 0:
            c.setFillColor(white)
            c.setStrokeColor(ROW_BORDER)
            c.setLineWidth(0.35)
            c.roundRect(left, row_y, content_w, row_h, 1.2 * MM, stroke=1, fill=1)
        text(c, left + 4 * MM, row_y + 2.1 * MM, duration, "Segoe", 8.3, TEXT)
        right(c, right_edge - 4 * MM, row_y + 2.0 * MM, price, "Segoe-Bold", 8.8, GREEN)
        row_y -= row_h
    return row_y


def draw_address_card(c, left, right_edge, y):
    content_w = right_edge - left
    height = 19 * MM
    c.setFillColor(white)
    c.setStrokeColor(ROW_BORDER)
    c.setLineWidth(0.55)
    c.roundRect(left, y, content_w, height, 2 * MM, stroke=1, fill=1)
    text(c, left + 4 * MM, y + 13.5 * MM, "АДРЕС НА КАБИНЕТА", "Segoe-Bold", 6.5, GOLD)
    text(c, left + 4 * MM, y + 8.2 * MM, "Самостоятелен кабинет в Amanicure Academy & Salon", "Segoe-Bold", 7.1, GREEN)
    text(c, left + 4 * MM, y + 3.3 * MM, "ж.к. Младост 1А, ул. „Кръстю Раковски“ 510, 1729 София", "Segoe", 7.0, TEXT)


def draw_contact_card(c, left, right_edge, y):
    content_w = right_edge - left
    height = 37 * MM
    c.setFillColor(white)
    c.setStrokeColor(ROW_BORDER)
    c.setLineWidth(0.6)
    c.roundRect(left, y, content_w, height, 2.5 * MM, stroke=1, fill=1)

    text(c, left + 5 * MM, y + 29 * MM, "ОБАДЕТЕ СЕ ЗА БЕЗПЛАТНА КОНСУЛТАЦИЯ", "Segoe-Bold", 7.0, GREEN)
    text(c, left + 5 * MM, y + 21.5 * MM, "0877 639 451", "Georgia-Bold", 11.5, GREEN)

    qr_size = 24 * MM
    qr_x = right_edge - 3.5 * MM - qr_size
    c.setStrokeColor(ROW_BORDER)
    c.setLineWidth(0.5)
    c.line(left + 5 * MM, y + 17 * MM, qr_x - 4 * MM, y + 17 * MM)
    text(c, left + 5 * MM, y + 10.5 * MM, "ЗАПАЗЕТЕ ЧАС ОНЛАЙН В STUDIO24", "Segoe-Bold", 7.0, GREEN)
    text(c, left + 5 * MM, y + 4.7 * MM, "Сканирайте QR кода или посетете elektroepil.com", "Segoe", 6.5, MUTED)

    qr_y = y + (height - qr_size) / 2
    with Image.open(QR_IMAGE) as qr:
        c.drawImage(
            ImageReader(qr.convert("RGB")),
            qr_x,
            qr_y,
            width=qr_size,
            height=qr_size,
            preserveAspectRatio=True,
            anchor="c",
        )


def draw_back(c, left, right_edge):
    page_base(c)
    draw_header(c, left)

    title_y = PAGE_H - 27 * MM - 10 * MM
    text(c, left, title_y, "ЦЕНОРАЗПИС — ЕЛЕКТРОЕПИЛАЦИЯ", "Georgia-Bold", 13.8, GREEN)
    text(c, left, title_y - 6.5 * MM, "Първите 15 мин — фиксирана цена, след това —", "Segoe", 7.7, MUTED)
    text(c, left, title_y - 10.8 * MM, "поминутно (0,70 € / мин).", "Segoe", 7.7, MUTED)
    text(c, left, title_y - 17.5 * MM, "Редовни цени • коледна отстъпка −20% до 31 януари", "Segoe-Bold", 7.1, GOLD)

    table_bottom = draw_price_table(c, left, right_edge, title_y - 22 * MM)
    text(
        c,
        left,
        table_bottom - 3.4 * MM,
        "*Часовете са ориентировъчни за удобство; отчитането е поминутно.",
        "Segoe",
        6.4,
        MUTED,
    )

    draw_address_card(c, left, right_edge, Y0 + 61 * MM)
    draw_contact_card(c, left, right_edge, Y0 + 16 * MM)

    c.setFillColor(GREEN)
    c.rect(0, 0, PAGE_W, Y0 + 8 * MM, stroke=0, fill=1)
    centered(c, PAGE_W / 2, Y0 + 2.5 * MM, "ANNA KOZAK • ЕЛЕКТРОЕПИЛАЦИЯ", "Segoe-Bold", 6.4, white)

    crop_marks(c)
    c.showPage()


def main():
    for asset in (QR_IMAGE, LOGO_IMAGE, PORTRAIT_IMAGE):
        if not asset.is_file():
            raise FileNotFoundError(f"Не е намерен необходим файл: {asset}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    c.setTitle("Анна Козак | Двустранен рекламен флаер A5")
    c.setAuthor("Анна Козак • Електроепилация")
    draw_front(c, X0 + 9 * MM, X0 + TRIM_W - 9 * MM)
    draw_back(c, X0 + 9 * MM, X0 + TRIM_W - 9 * MM)
    c.save()
    print(OUT)


if __name__ == "__main__":
    main()
