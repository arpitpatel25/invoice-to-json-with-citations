"""Makes sample-invoice.pdf: a made-up invoice (no real company) to try the script on."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1654, 2339  # A4 at 200 dpi


def font(size, bold=False):
    for f in (("/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"),
              ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
d.text((120, 120), "Northwind Print Supply", font=font(54, True), fill="black")
d.text((120, 195), "14 Harbor Lane, Portland, OR 97201", font=font(28), fill="black")
d.text((1150, 120), "INVOICE", font=font(60, True), fill="black")
d.text((1150, 205), "Invoice no.  INV-2041", font=font(30), fill="black")
d.text((1150, 250), "Date  2026-03-01", font=font(30), fill="black")
d.text((1150, 295), "Due  2026-03-31", font=font(30), fill="black")
d.text((120, 380), "Bill to", font=font(30, True), fill="black")
d.text((120, 425), "Juniper Bakery LLC", font=font(30), fill="black")
d.text((120, 468), "88 Mill Street, Salem, OR 97301", font=font(28), fill="black")

rows = [("A4 paper, 80 gsm, box of 5 reams", 12, 38.50), ("Toner cartridge, black, TN-760", 4, 74.25),
        ("Thermal labels 4x6, roll of 500", 20, 11.90), ("Delivery", 1, 45.00)]
y = 600
d.rectangle([120, y, W - 120, y + 60], fill=(235, 235, 235))
for x, t in [(140, "Description"), (900, "Qty"), (1080, "Unit price"), (1330, "Amount")]:
    d.text((x, y + 13), t, font=font(28, True), fill="black")
y += 60
subtotal = 0.0
for desc, qty, price in rows:
    amount = qty * price
    subtotal += amount
    d.text((140, y + 16), desc, font=font(28), fill="black")
    d.text((900, y + 16), str(qty), font=font(28), fill="black")
    d.text((1080, y + 16), f"{price:,.2f}", font=font(28), fill="black")
    d.text((1330, y + 16), f"{amount:,.2f}", font=font(28), fill="black")
    y += 64
    d.line([120, y, W - 120, y], fill=(200, 200, 200), width=2)
tax = round(subtotal * 0.05, 2)
y += 40
for label, value, bold in [("Subtotal", subtotal, False), ("Tax (5%)", tax, False), ("Total due (USD)", subtotal + tax, True)]:
    d.text((1000, y), label, font=font(30, bold), fill="black")
    d.text((1330, y), f"{value:,.2f}", font=font(30, bold), fill="black")
    y += 56
d.text((120, y + 120), "Payment terms: Net 30. Bank transfer to Northwind Print Supply.", font=font(26), fill="black")
img.save("sample-invoice.pdf", resolution=200)
img.save("sample-invoice.png")
print("subtotal", subtotal, "tax", tax, "total", subtotal + tax)
