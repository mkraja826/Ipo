import re
from decimal import Decimal
from hashlib import sha256
from io import BytesIO

PRICE=re.compile(r"\b(?:final issue price|final offer price)\s*(?:is|of|:)?\s*(?:₹|Rs\.?|INR)\s*([\d,]+(?:\.\d{1,2})?)(?![\d,]|\.\d)",re.I)
FINANCIAL=re.compile(r"\b(?:revenue from operations|profit after tax|total borrowings|net cash from operating activities|return on net worth)\b",re.I)

def extract_pages(pages,digest):
    prices=[]
    financial=[]
    for number,page in enumerate(pages,1):
        text=" ".join((page or "").split())
        for match in PRICE.finditer(text):
            value=Decimal(match.group(1).replace(",",""))
            if value>0:
                prices.append({"value":str(value),"page":number,"excerpt":text[max(0,match.start()-80):match.end()+80],"sha256":digest,"verified":False})
        for match in FINANCIAL.finditer(text):
            financial.append({"label":match.group(),"page":number,"excerpt":text[max(0,match.start()-40):match.end()+180],"sha256":digest,"verified":False})
    return {"price_candidates":prices,"financial_review_locations":financial,"status":"manual_review_required"}

def extract_pdf(raw):
    if len(raw)>20*1024*1024 or not raw.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF")
    from pypdf import PdfReader
    reader=PdfReader(BytesIO(raw))
    if reader.is_encrypted or len(reader.pages)>1500:
        raise ValueError("Unsupported PDF")
    return extract_pages((p.extract_text() for p in reader.pages),sha256(raw).hexdigest())
