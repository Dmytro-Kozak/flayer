# Двустранен флаер Anna Kozak

Генераторът `build_flyer.py` създава вертикален флаер A5 на български език:

- `side1_front.png` — лице, 1748 × 2480 px, 300 DPI.
- `side2_back.png` — гръб с избледняло фоново фото, ценоразпис, адрес, телефон и QR код, 1748 × 2480 px, 300 DPI.
- `hanna_kozak_flyer_A5_print_4.pdf` — двустраничен PDF във формат A5.

Необходимите изображения са в `assets/`: снимката от процедурата `content_4cd57e_extra.jpg`, QR кодът за Instagram `instagram_qr.png` (изрязан от `instagram_qr_source.jpg`) и монограмата `ak_monogram.png`. Скриптът използва Georgia и Segoe UI от `C:\Windows\Fonts`.

## Генериране в Windows

```powershell
py -m pip install reportlab Pillow
py .\build_flyer.py
```

В PDF страниците са с размер A5 и съдържат безопасно поле около 7 mm. За двустранен печат изберете обръщане по дългия ръб.
