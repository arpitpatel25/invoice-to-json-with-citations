"""Invoice (PDF, scan or photo) -> JSON, with the box on the page each value was read from.

    pip install "readanydoc[engine]"
    export ANTHROPIC_API_KEY=...
    python invoice_to_json.py sample-invoice.pdf

Writes <name>.json (values + citations) and <name>-boxes.png (the page with every citation drawn on it).
"""
import json
import sys
from pathlib import Path
from typing import Optional

import pypdfium2 as pdfium
import readanydoc
from PIL import Image, ImageDraw
from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    amount: Optional[float] = None


class Invoice(BaseModel):
    vendor: Optional[str] = Field(None, description="who issued the invoice")
    customer: Optional[str] = Field(None, description="who is billed")
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = Field(None, description="as YYYY-MM-DD when the date is unambiguous")
    due_date: Optional[str] = None
    currency: Optional[str] = None
    line_items: list[LineItem] = []
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    total: Optional[float] = None


def checks(inv: Invoice) -> list[str]:
    """The document's own arithmetic. A failure here is worth more than any confidence score."""
    problems = []
    amounts = [i.amount for i in inv.line_items if i.amount is not None]
    if inv.subtotal is not None and amounts and abs(sum(amounts) - inv.subtotal) > 0.01:
        problems.append(f"line items add up to {sum(amounts):.2f}, subtotal says {inv.subtotal:.2f}")
    if None not in (inv.subtotal, inv.tax, inv.total) and abs(inv.subtotal + inv.tax - inv.total) > 0.01:
        problems.append(f"subtotal + tax = {inv.subtotal + inv.tax:.2f}, total says {inv.total:.2f}")
    return problems


def first_page(path: Path) -> Image.Image:
    if path.suffix.lower() == ".pdf":
        return pdfium.PdfDocument(str(path))[0].render(scale=2).to_pil().convert("RGB")
    return Image.open(path).convert("RGB")


def draw_boxes(path: Path, citations: dict, out: Path) -> None:
    page = first_page(path)
    w, h = page.size
    draw = ImageDraw.Draw(page)
    for field, cites in citations.items():
        for c in cites:
            b = c.get("bbox")
            if not b or b.get("page", 1) != 1:
                continue
            x0, y0 = b["left"] * w, b["top"] * h
            x1, y1 = x0 + b["width"] * w, y0 + b["height"] * h
            color = (14, 120, 80) if c.get("confidence") == "high" else (200, 120, 20)
            draw.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], outline=color, width=3)
            draw.text((x0 - 3, y0 - 16), field, fill=color)
    page.save(out)


def main(path: Path) -> None:
    result = readanydoc.extract(path, schema=Invoice)
    invoice: Invoice = result.data
    citations = {k: [c.model_dump(exclude_none=True) for c in v] for k, v in result.citations.items()}
    out = {
        "data": invoice.model_dump(),
        "checks_failed": checks(invoice),
        "citations": citations,
        "warnings": result.warnings,
        "cost_usd": result.usage.cost_usd,
        "seconds": round(result.usage.seconds, 1),
    }
    path.with_suffix(".json").write_text(json.dumps(out, indent=2))
    draw_boxes(path, citations, path.with_name(path.stem + "-boxes.png"))
    print(json.dumps(out["data"], indent=2))
    print("checks failed:", out["checks_failed"] or "none")
    print(f"cost ${out['cost_usd']:.4f}, {out['seconds']} s")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "sample-invoice.pdf"))
