# invoice to JSON, with the box each value came from

One script. Give it an invoice (PDF, scan or phone photo) and it gives back the fields as JSON, plus where on the
page every value was read from, so a person can check it in a second instead of re-reading the invoice.

![sample invoice with a box around every extracted value](sample-invoice-boxes.png)

It uses [ReadAnyDoc](https://github.com/arpitpatel25/ReadAnyDoc) (open source, Apache-2.0), which reads the page
with Claude Haiku 5.5 on your own Anthropic key. Nothing is uploaded to a parsing service.

## Run it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...
python invoice_to_json.py sample-invoice.pdf      # or your own file
```

Needs Python 3.12 or 3.13, and Tesseract for scans (`brew install tesseract` / `apt install tesseract-ocr`). The
first run downloads about 200 MB of layout and OCR weights, so it is slow once.

On the sample it took 28 seconds and cost $0.0046.

## What you get

`sample-invoice.json`:

```json
{
  "vendor": "Northwind Print Supply",
  "customer": "Juniper Bakery LLC",
  "invoice_number": "INV-2041",
  "invoice_date": "2026-03-01",
  "due_date": "2026-03-31",
  "currency": "USD",
  "line_items": [
    {"description": "A4 paper, 80 gsm, box of 5 reams", "quantity": 12.0, "unit_price": 38.5, "amount": 462.0},
    {"description": "Toner cartridge, black, TN-760", "quantity": 4.0, "unit_price": 74.25, "amount": 297.0},
    {"description": "Thermal labels 4x6, roll of 500", "quantity": 20.0, "unit_price": 11.9, "amount": 238.0},
    {"description": "Delivery", "quantity": 1.0, "unit_price": 45.0, "amount": 45.0}
  ],
  "subtotal": 1042.0,
  "tax": 52.1,
  "total": 1094.1
}
```

and for every field, a citation: the words it was read from and a box (fractions of the page, page numbers from 1):

```json
"total": [{"content": "1,094.10", "bbox": {"left": 0.81, "top": 0.46, "width": 0.07, "height": 0.01, "page": 1}, "confidence": "high"}]
```

`sample-invoice-boxes.png` is the page with those boxes drawn on it (green = high confidence, amber = lower).

## The two checks in the script

Models rarely misread a digit. What goes wrong is a dropped row or a number that "would make sense there". An
invoice carries its own checksum, so the script tests it with no model call:

- do the line amounts add up to the subtotal?
- is subtotal + tax the total?

If either fails it is listed under `checks_failed`. Count the rows first when that happens.

## Where it is not perfect

Look at the last row of the picture. "Delivery" has 45.00 twice (unit price and amount), and both citations landed
on the first one. The values are right, the box for the amount is on the wrong cell. Same number printed twice on
one line is the case to watch.

Also: it is slow next to hosted parsers (20-50 seconds a page), and handwriting costs more because those pages go
to a bigger model.

## Change the fields

The schema is a plain pydantic class at the top of `invoice_to_json.py`. Add `po_number: Optional[str] = None` or
whatever your invoices have and run it again. More on extraction:
[readanydoc.com/docs/guides/extract](https://readanydoc.com/docs/guides/extract/).

The sample invoice is made up (`make_sample.py` draws it). No real company.

Related: [bank statement to CSV](https://github.com/arpitpatel25/bank-statement-to-csv),
[insurance claim form to JSON](https://github.com/arpitpatel25/insurance-claim-form-to-json) (handwriting and ticked boxes),
[contract key terms with a source for every value](https://gist.github.com/arpitpatel25/ea5f0051aaced483a62077cf681797c6).

Guides: [scanned invoices to JSON in Python](https://readanydoc.com/docs/use-cases/scanned-invoices-to-json/),
[how to check numbers an LLM extracted from a PDF](https://readanydoc.com/docs/use-cases/check-extracted-numbers/),
[show where a value came from on the page](https://readanydoc.com/docs/use-cases/show-source-on-page/).


Apache-2.0.
