from pathlib import Path

from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


FLYER_DIR = Path(__file__).resolve().parent
OUT = FLYER_DIR / "hanna_kozak_pricelist_A4_bw.pdf"
FONT_DIR = Path(r"C:\Windows\Fonts")

pdfmetrics.registerFont(TTFont("Georgia", str(FONT_DIR / "georgia.ttf")))
pdfmetrics.registerFont(TTFont("Georgia-Bold", str(FONT_DIR / "georgiab.ttf")))
pdfmetrics.registerFont(TTFont("Georgia-Italic", str(FONT_DIR / "georgiai.ttf")))
pdfmetrics.registerFont(TTFont("Segoe", str(FONT_DIR / "segoeui.ttf")))
pdfmetrics.registerFont(TTFont("Segoe-Bold", str(FONT_DIR / "segoeuib.ttf")))

MM = 72 / 25.4
PAGE_W, PAGE_H = 210 * MM, 297 * MM  # A4 без вылетов под обычную печать

BLACK = HexColor("#111111")
DARK = HexColor("#222222")
MUTED = HexColor("#555555")
ROW_ALT = HexColor("#F2F2F2")
HEADER_BG = HexColor("#E2E2E2")
BORDER = HexColor("#CCCCCC")


def text(c, x, y, value, font="Segoe", size=10, color=DARK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x, y, value)


def centered(c, x, y, value, font="Segoe", size=10, color=DARK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawCentredString(x, y, value)


def right(c, x, y, value, font="Segoe", size=10, color=DARK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawRightString(x, y, value)


def draw_pricelist_a4(c):
    c.setFillColor(white)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    left = 18 * MM
    right_edge = PAGE_W - 18 * MM
    content_w = right_edge - left

    # Верхний блок без тёмной заливки (экономия тонера, чёткая Ч/Б печать)
    y = PAGE_H - 22 * MM
    c.setFillColor(BLACK)
    c.circle(left + 6 * MM, y + 2 * MM, 6 * MM, stroke=0, fill=1)
    centered(c, left + 6 * MM, y - 0.3 * MM, "H", "Georgia-Bold", 18, white)

    text(c, left + 16 * MM, y + 3.2 * MM, "ANNA KOZAK", "Georgia-Bold", 15, BLACK)
    text(c, left + 16 * MM, y - 2.5 * MM, "ЕЛЕКТРОЕПИЛАЦИЯ • ШУГАРИНГ • КОЛА МАСКА", "Segoe", 8.5, MUTED)

    y -= 9 * MM
    c.setStrokeColor(BLACK)
    c.setLineWidth(1.2)
    c.line(left, y, right_edge, y)

    y -= 13 * MM
    text(c, left, y, "ЦЕНОРАЗПИС", "Georgia-Bold", 24, BLACK)
    y -= 11 * MM

    # Блок 1: ЕЛЕКТРОЕПИЛАЦИЯ
    c.setFillColor(BLACK)
    c.roundRect(left, y - 1.5 * MM, 3.5 * MM, 6 * MM, 1.2 * MM, stroke=0, fill=1)
    text(c, left + 7 * MM, y, "ЕЛЕКТРОЕПИЛАЦИЯ", "Georgia-Bold", 13.5, BLACK)
    y -= 6 * MM
    text(c, left, y, "Заплащане на минута. Минимална продължителност на процедурата: 15 минути.", "Segoe", 9.5, MUTED)
    y -= 7.5 * MM

    c.setFillColor(HEADER_BG)
    c.roundRect(left, y - 2.3 * MM, content_w, 7.5 * MM, 1.5 * MM, stroke=0, fill=1)
    text(c, left + 4 * MM, y, "ВРЕМЕТРАЕНЕ", "Segoe-Bold", 9, BLACK)
    right(c, right_edge - 4 * MM, y, "ЦЕНА", "Segoe-Bold", 9, BLACK)
    y -= 7.5 * MM

    electro = [
        ("15 минути (фиксирана цена)", "15 €"),
        ("30 минути", "21 €"),
        ("1 час", "42 €"),
        ("2 часа", "84 €"),
        ("3 часа", "126 €"),
        ("4 часа", "168 €"),
    ]
    row_h = 7.2 * MM
    for i, (duration, price) in enumerate(electro):
        if i % 2 == 0:
            c.setFillColor(ROW_ALT)
            c.roundRect(left, y - 2.0 * MM, content_w, row_h, 1.2 * MM, stroke=0, fill=1)
        text(c, left + 4 * MM, y, duration, "Segoe", 10.5, DARK)
        right(c, right_edge - 4 * MM, y, price, "Segoe-Bold", 10.8, BLACK)
        y -= row_h

    y -= 7 * MM

    # Блок 2: ШУГАРИНГ И КОЛА МАСКА
    c.setFillColor(BLACK)
    c.roundRect(left, y - 1.5 * MM, 3.5 * MM, 6 * MM, 1.2 * MM, stroke=0, fill=1)
    text(c, left + 7 * MM, y, "ШУГАРИНГ И КОЛА МАСКА", "Georgia-Bold", 13.5, BLACK)
    y -= 6 * MM
    text(c, left, y, "Цените са еднакви за двете процедури.", "Segoe", 9.5, MUTED)
    y -= 7.5 * MM

    col_sugar_x = right_edge - 55 * MM
    c.setFillColor(HEADER_BG)
    c.roundRect(left, y - 2.3 * MM, content_w, 7.5 * MM, 1.5 * MM, stroke=0, fill=1)
    text(c, left + 4 * MM, y, "ЗОНА", "Segoe-Bold", 9, BLACK)
    centered(c, col_sugar_x, y, "ШУГАРИНГ", "Segoe-Bold", 8.8, BLACK)
    right(c, right_edge - 4 * MM, y, "КОЛА МАСКА", "Segoe-Bold", 8.8, BLACK)
    y -= 7.5 * MM

    services = [
        ("Подмишници", "10 €"),
        ("Цели крака", "30 €"),
        ("1/2 крака", "15 €"),
        ("Цели ръце", "15 €"),
        ("1/2 ръце", "10 €"),
        ("Корем", "9 €"),
        ("Пълен интим", "20 €"),
        ("Бикини зона", "10 €"),
        ("Кръст", "15 €"),
        ("Една зона от лицето", "10 €"),
        ("Гръб", "25 €"),
    ]
    service_row_h = 7.0 * MM
    for i, (name, price) in enumerate(services):
        if i % 2 == 0:
            c.setFillColor(ROW_ALT)
            c.roundRect(left, y - 2.0 * MM, content_w, service_row_h, 1.2 * MM, stroke=0, fill=1)
        text(c, left + 4 * MM, y, name, "Segoe", 10.2, DARK)
        centered(c, col_sugar_x, y, price, "Segoe-Bold", 10.2, BLACK)
        right(c, right_edge - 4 * MM, y, price, "Segoe-Bold", 10.2, BLACK)
        y -= service_row_h

    # Футер с контактами для стены/папки в кабинете
    footer_y = 16 * MM
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.8)
    c.line(left, footer_y + 7 * MM, right_edge, footer_y + 7 * MM)
    text(c, left, footer_y, "БЛАГОДАРЯ ВИ ЗА ДОВЕРИЕТО!", "Georgia-Italic", 10.5, BLACK)
    right(c, right_edge, footer_y, "Тел.: 0877 639 451", "Segoe-Bold", 10.5, BLACK)

    c.showPage()


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    c.setTitle("Anna Kozak | A4 черно-бял ценоразпис")
    c.setAuthor("Anna Kozak Electroepilation Studio")
    draw_pricelist_a4(c)
    c.save()
    print(OUT)


if __name__ == "__main__":
    main()