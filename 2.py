import os
import pypdf
import weasyprint


def extract_assets_from_pdf(pdf_path: str, out_dir: str = "flyer_assets") -> dict:
    """Extracts embedded images (such as QR and hero photo) from an existing flyer PDF."""
    os.makedirs(out_dir, exist_ok=True)
    assets = {}
    if not os.path.exists(pdf_path):
        return assets

    reader = pypdf.PdfReader(pdf_path)
    for p_idx, page in enumerate(reader.pages):
        for img_idx, img in enumerate(page.images):
            ext = os.path.splitext(img.name)[1].lower() or ".png"
            target = os.path.join(out_dir, f"p{p_idx + 1}_img{img_idx + 1}{ext}")
            with open(target, "wb") as f:
                f.write(img.data)
            # Heuristically identify QR image by smaller byte size vs. hero photo
            if len(img.data) < 300_000 and "qr" not in assets:
                assets["qr"] = os.path.abspath(target)
            elif "hero" not in assets:
                assets["hero"] = os.path.abspath(target)
    return assets


ELECTRO_RATES = [
    ("15 минути (фиксирана цена)", "15 €"),
    ("30 минути", "21 €"),
    ("1 час", "42 €"),
    ("2 часа", "84 €"),
    ("3 часа", "126 €"),
    ("4 часа", "168 €"),
]

DEPILATION_ZONES = [
    ("Подмишници", "10 €"),
    ("Цели крака", "30 €"),
    ("1/2 крака", "15 €"),
    ("Цели ръце", "15 €"),
    ("1/2 ръце", "10 €"),
    ("Корем", "10 €"),
    ("Пълен интим", "20 €"),
    ("Бикини зона", "10 €"),
    ("Кръст", "15 €"),
    ("Една зона от лицето", "10 €"),
    ("Гръб", "25 €"),
]


def build_html(assets: dict) -> str:
    electro_rows_html = "\n".join(
        f"<tr><td class='dur'>{dur}</td><td class='price'>{price}</td></tr>"
        for dur, price in ELECTRO_RATES
    )

    mid = (len(DEPILATION_ZONES) + 1) // 2
    left_zones = DEPILATION_ZONES[:mid]
    right_zones = DEPILATION_ZONES[mid:]

    def render_zone_table(rows):
        trs = "\n".join(
            f"<tr><td class='zone'>{z}</td><td class='zprice'>{p}</td></tr>"
            for z, p in rows
        )
        return (
            "<table class='zone-table'>"
            "<thead><tr><th>ЗОНА</th><th>ЦЕНА</th></tr></thead>"
            f"<tbody>{trs}</tbody></table>"
        )

    hero_img_html = (
        f'<img class="hero-img" src="file://{assets["hero"]}" alt="Гладка кожа" />'
        if "hero" in assets
        else '<div class="hero-placeholder"></div>'
    )
    qr_img_html = (
        f'<img class="qr-img" src="file://{assets["qr"]}" alt="QR код за онлайн записване" />'
        if "qr" in assets
        else '<div class="qr-placeholder">QR</div>'
    )

    return f"""<!DOCTYPE html>
<html lang="bg">
<head>
<meta charset="UTF-8" />
<style>
  @page {{
    size: 436.5354pt 612.2835pt;
    margin: 0;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  body {{
    font-family: "Noto Sans", "DejaVu Sans", sans-serif;
    color: #1c2420;
    background: #faf7f2;
    -webkit-font-smoothing: antialiased;
  }}

  .page {{
    width: 436.5354pt;
    height: 612.2835pt;
    position: relative;
    overflow: hidden;
    page-break-after: always;
  }}

  .page:last-child {{
    page-break-after: auto;
  }}

  /* PAGE 1: REDESIGNED PRICE LIST */
  .p1 {{
    background: #faf7f2;
    padding: 20pt 24pt 18pt 24pt;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .p1-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1pt solid #d8ccb6;
    padding-bottom: 8pt;
  }}

  .brand-lockup {{
    display: flex;
    align-items: center;
    gap: 8pt;
  }}

  .mono-badge {{
    width: 22pt;
    height: 22pt;
    border-radius: 50%;
    background: #163327;
    color: #e6cfa0;
    font-family: "Noto Serif", "DejaVu Serif", serif;
    font-size: 11pt;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  .brand-name {{
    font-size: 9.5pt;
    font-weight: 700;
    letter-spacing: 1.4pt;
    color: #163327;
  }}

  .brand-sub {{
    font-size: 6.5pt;
    letter-spacing: 0.8pt;
    color: #5c6962;
    text-transform: uppercase;
  }}

  .doc-tag {{
    font-family: "Noto Serif", "DejaVu Serif", serif;
    font-size: 13pt;
    font-weight: 700;
    letter-spacing: 1.5pt;
    color: #163327;
  }}

  /* 10% FIRST-VISIT FLYER DISCOUNT BANNER */
  .promo-banner {{
    margin-top: 8pt;
    background: #163327;
    color: #faf7f2;
    border-left: 3.5pt solid #c8a96e;
    border-radius: 4pt;
    padding: 7.5pt 11pt;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10pt;
  }}

  .promo-badge {{
    background: #c8a96e;
    color: #163327;
    font-weight: 800;
    font-size: 11pt;
    padding: 3.5pt 7pt;
    border-radius: 3pt;
    white-space: nowrap;
  }}

  .promo-copy {{
    font-size: 7.3pt;
    line-height: 1.35;
  }}

  .promo-copy strong {{
    color: #f0d7a3;
    font-size: 7.8pt;
    display: block;
    margin-bottom: 1.5pt;
  }}

  .section-title {{
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 1pt;
    color: #163327;
    text-transform: uppercase;
    margin-top: 9pt;
    margin-bottom: 3pt;
    display: flex;
    align-items: baseline;
    justify-content: space-between;
  }}

  .section-note {{
    font-size: 6.6pt;
    font-weight: 400;
    letter-spacing: 0;
    text-transform: none;
    color: #55625b;
  }}

  .rate-note {{
    font-size: 6.7pt;
    color: #4a5750;
    margin-bottom: 4pt;
    line-height: 1.3;
  }}

  .electro-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.5pt;
    background: #ffffff;
    border: 0.6pt solid #e3dac8;
  }}

  .electro-table th {{
    background: #efe8d8;
    color: #163327;
    font-weight: 700;
    font-size: 6.8pt;
    letter-spacing: 0.6pt;
    padding: 4pt 7pt;
    text-align: left;
  }}

  .electro-table th:last-child {{
    text-align: right;
  }}

  .electro-table td {{
    padding: 3.6pt 7pt;
    border-top: 0.5pt solid #eee7da;
  }}

  .electro-table tr:nth-child(even) td {{
    background: #fcfaf6;
  }}

  .electro-table td.price {{
    text-align: right;
    font-weight: 700;
    color: #163327;
  }}

  .zones-grid {{
    display: flex;
    gap: 8pt;
    margin-top: 3pt;
  }}

  .zone-table {{
    width: 50%;
    border-collapse: collapse;
    font-size: 7pt;
    background: #ffffff;
    border: 0.6pt solid #e3dac8;
  }}

  .zone-table th {{
    background: #efe8d8;
    color: #163327;
    font-weight: 700;
    font-size: 6.4pt;
    letter-spacing: 0.5pt;
    padding: 3.2pt 5.5pt;
    text-align: left;
  }}

  .zone-table th:last-child {{
    text-align: right;
  }}

  .zone-table td {{
    padding: 2.8pt 5.5pt;
    border-top: 0.5pt solid #eee7da;
  }}

  .zone-table tr:nth-child(even) td {{
    background: #fcfaf6;
  }}

  .zone-table td.zprice {{
    text-align: right;
    font-weight: 700;
    color: #163327;
    white-space: nowrap;
  }}

  .care-box {{
    margin-top: 7pt;
    padding: 5.5pt 8pt;
    background: #f2ece0;
    border-radius: 3pt;
    font-size: 6.5pt;
    line-height: 1.35;
    color: #3a4640;
  }}

  .p1-footer {{
    margin-top: 7pt;
    padding-top: 6pt;
    border-top: 0.8pt solid #d8ccb6;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 7.2pt;
    color: #163327;
  }}

  .thanks {{
    font-weight: 700;
    letter-spacing: 0.5pt;
  }}

  .phone {{
    font-weight: 700;
    font-size: 8.2pt;
  }}

  /* PAGE 2: BRAND & ELECTROLYSIS BENEFITS */
  .p2 {{
    background: #163327;
    color: #faf7f2;
    display: flex;
    flex-direction: column;
  }}

  .hero-wrap {{
    height: 235pt;
    width: 100%;
    overflow: hidden;
    border-bottom: 2.5pt solid #c8a96e;
  }}

  .hero-img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}

  .hero-placeholder {{
    width: 100%;
    height: 100%;
    background: #284639;
  }}

  .p2-body {{
    flex: 1;
    padding: 14pt 24pt 18pt 24pt;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .p2-top-brand {{
    display: flex;
    align-items: center;
    gap: 7pt;
    font-size: 8pt;
    letter-spacing: 1pt;
    color: #e6cfa0;
  }}

  .p2-top-brand .dot {{
    width: 15pt;
    height: 15pt;
    border-radius: 50%;
    background: #c8a96e;
    color: #163327;
    font-family: "Noto Serif", "DejaVu Serif", serif;
    font-weight: 700;
    font-size: 8.5pt;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }}

  .headline {{
    font-family: "Noto Serif", "DejaVu Serif", serif;
    font-size: 18pt;
    font-weight: 700;
    color: #ffffff;
    margin-top: 6pt;
  }}

  .subheadline {{
    font-style: italic;
    font-size: 10pt;
    color: #d7be8d;
    margin-bottom: 8pt;
  }}

  .bullets {{
    list-style: none;
    font-size: 7.6pt;
    line-height: 1.45;
    color: #e7ece9;
  }}

  .bullets li::before {{
    content: "• ";
    color: #c8a96e;
    font-weight: bold;
  }}

  .consult-box {{
    border: 0.9pt solid #c8a96e;
    border-radius: 5pt;
    padding: 7pt 11pt;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(255, 255, 255, 0.04);
    margin: 8pt 0;
  }}

  .consult-kicker {{
    font-size: 6.5pt;
    letter-spacing: 0.8pt;
    color: #d7be8d;
    text-transform: uppercase;
  }}

  .consult-main {{
    font-size: 11pt;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: 0.5pt;
  }}

  .consult-link {{
    font-size: 7.2pt;
    color: #e6cfa0;
  }}

  .p2-bottom {{
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 12pt;
  }}

  .cta-title {{
    font-size: 9pt;
    font-weight: 700;
    letter-spacing: 0.7pt;
    color: #ffffff;
    margin-bottom: 3pt;
  }}

  .cta-sub {{
    font-size: 7pt;
    color: #c9d4ce;
    margin-bottom: 5pt;
  }}

  .loc-line {{
    font-size: 7pt;
    line-height: 1.35;
    color: #e7ece9;
  }}

  .qr-card {{
    background: #ffffff;
    padding: 5pt;
    border-radius: 5pt;
    width: 74pt;
    height: 74pt;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}

  .qr-img {{
    width: 100%;
    height: 100%;
    object-fit: contain;
  }}
</style>
</head>
<body>
  <!-- PAGE 1 -->
  <section class="page p1">
    <div>
      <div class="p1-header">
        <div class="brand-lockup">
          <div class="mono-badge">H</div>
          <div>
            <div class="brand-name">ANNA KOZAK</div>
            <div class="brand-sub">ЕЛЕКТРОЕПИЛАЦИЯ • ДЕПИЛАЦИЯ</div>
          </div>
        </div>
        <div class="doc-tag">ЦЕНОРАЗПИС</div>
      </div>

      <div class="promo-banner">
        <div class="promo-badge">–10%</div>
        <div class="promo-copy">
          <strong>–10% ОТСТЪПКА ЗА ПЪРВО ПОСЕЩЕНИЕ С ТОЗИ ФЛАЕР</strong>
          Важи при представяне на флаера при първо посещение за електроепилация или депилация.
          Посочете промоцията при записване по телефон или онлайн.
        </div>
      </div>

      <div class="section-title">
        <span>ЕЛЕКТРОЕПИЛАЦИЯ</span>
        <span class="section-note">Мин. продължителност: 15 мин</span>
      </div>
      <div class="rate-note">
        Заплащане на минута след фиксирания старт (ориентировъчно 0,70 €/мин след 30-ата минута).
      </div>
      <table class="electro-table">
        <thead>
          <tr><th>ВРЕМЕТРАЕНЕ</th><th>ЦЕНА</th></tr>
        </thead>
        <tbody>
          {electro_rows_html}
        </tbody>
      </table>

      <div class="section-title">
        <span>ЗАХАРНА ДЕПИЛАЦИЯ И КОЛА МАСКА</span>
        <span class="section-note">Еднакви цени за двете процедури</span>
      </div>
      <div class="zones-grid">
        {render_zone_table(left_zones)}
        {render_zone_table(right_zones)}
      </div>

      <div class="care-box">
        <strong>Полезно преди и след процедура:</strong> Възможност за комбиниране на зони при едно посещение.
        За депилация — подходяща дължина на косъма; след електроепилация — без слънце, сауна и агресивна козметика за 24–48 ч.
      </div>
    </div>

    <div class="p1-footer">
      <div class="thanks">БЛАГОДАРЯ ВИ ЗА ДОВЕРИЕТО!</div>
      <div class="phone">Тел.: 0877 639 451</div>
    </div>
  </section>

  <!-- PAGE 2 -->
  <section class="page p2">
    <div class="hero-wrap">
      {hero_img_html}
    </div>
    <div class="p2-body">
      <div>
        <div class="p2-top-brand">
          <span class="dot">H</span>
          <span>ANNA KOZAK • ЕЛЕКТРОЕПИЛАЦИЯ</span>
        </div>
        <div class="headline">Гладка кожа</div>
        <div class="subheadline">Повече свобода всеки ден.</div>
        <ul class="bullets">
          <li>Подходяща за всички цветове и типове косъм – включително светли и тънки.</li>
          <li>Трайно елиминира космения фоликул.</li>
          <li>Медицинска стерилност – еднократни стерилни сонди.</li>
        </ul>
      </div>

      <div class="consult-box">
        <div>
          <div class="consult-kicker">ПЪРВОНАЧАЛНА КОНСУЛТАЦИЯ</div>
          <div class="consult-main">БЕЗПЛАТНА</div>
        </div>
        <div class="consult-link">Запишете се онлайн →</div>
      </div>

      <div class="p2-bottom">
        <div>
          <div class="cta-title">ЗАПАЗЕТЕ ЧАС</div>
          <div class="cta-sub">Сканирайте QR кода за онлайн записване и цени.</div>
          <div class="loc-line">
            <strong>Тел.: 0877 639 451</strong><br />
            Отделен кабинет в Amanicure Academy &amp; Salon<br />
            София, ж.к. Младост 1А, ул. „Кръстю Раковски“ 510
          </div>
        </div>
        <div class="qr-card">
          {qr_img_html}
        </div>
      </div>
    </div>
  </section>
</body>
</html>
"""


def generate_flyer(
    source_pdf: str = "hanna_kozak_flyer_A5_print.pdf",
    output_pdf: str = "hanna_kozak_flyer_A5_print_v2.pdf",
) -> str:
    assets = extract_assets_from_pdf(source_pdf)
    html_str = build_html(assets)
    weasyprint.HTML(string=html_str).write_pdf(output_pdf)
    return output_pdf


if __name__ == "__main__":
    out = generate_flyer()
    print("Generated:", out)