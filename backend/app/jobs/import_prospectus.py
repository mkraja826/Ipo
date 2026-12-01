import argparse
import hashlib
import json
from pathlib import Path
from app.adapters import prospectus

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("document")
    parser.add_argument("ipo_id")
    parser.add_argument("output")
    args = parser.parse_args()
    path = Path(args.document)
    if path.stat().st_size > 20_000_000:
        raise ValueError("Document too large")
    raw = path.read_bytes()
    extracted = prospectus.extract_pdf(raw)
    result = {
        "ipo_id": args.ipo_id,
        "document_sha256": hashlib.sha256(raw).hexdigest(),
        "extracted": extracted,
        "provenance_verified": False,
        "status": "pending_identity_and_source_review",
    }
    Path(args.output).write_text(json.dumps(result, default=str, indent=2), encoding="utf-8")
    print("Document extracted; independent review required")

if __name__ == "__main__":
    main()
