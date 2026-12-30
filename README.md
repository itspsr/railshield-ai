# RailShield AI

**Verify trust. Not just a ticket.**

Independent open-source research prototype for the Indian Railways RailTech challenge **IC0000000192** — counterfeit-resistant printed tickets.

[Website](https://itspsr.github.io/railshield-ai/) · [Challenge portal](https://railtech.indianrailways.gov.in/challenges?tab=live) · [Report issues](https://github.com/itspsr/railshield-ai/issues)

> Research only. Not affiliated with Indian Railways. All credentials are explicitly marked DEMO ONLY and cannot authorize travel.

![RailShield AI branding and concept illustration](docs/assets/preview.png)

## What works

| Capability | Prototype status |
|---|---|
| Ed25519 signed demo credentials | Implemented |
| Sample offline browser verification | Implemented on compatible secure browsers |
| Fresh demo QR issuance | Local FastAPI service |
| Payload alteration and wrong issuer rejection | Automated tests |
| Repeat scan review | Browser session and persistent SQLite server history |
| QR image/camera scan | Browser BarcodeDetector when supported; paste fallback |
| AI-assisted OCR text extraction | Local Tesseract OCR; manual comparison |
| Physical tamper-resistant paper, native Android APK, railway API | Not implemented |
| Cross-device offline replay prevention, production authentication, key rotation | Not implemented |

## Quick start

Python 3.12 recommended. Install Tesseract separately for OCR (optional); e.g. on Ubuntu, `sudo apt install tesseract-ocr`.

```sh
git clone https://github.com/itspsr/railshield-ai.git
cd railshield-ai
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 to run the demo; API documentation at http://127.0.0.1:8000/docs. On Windows activate with `.venv\Scripts\activate`. The static website can run on GitHub Pages with no server; the server-only tools are hidden there.

## How it works

1. A local issuer signs a synthetic credential with Ed25519; key generated on first run and stored in ignored local directory.
2. A QR encodes the signed token. The verifier uses a trusted public key, checks signature and expiry.
3. Session/server histories flag repeat scans for review, not automatic fraud determination.
4. OCR extracts text from an uploaded image for human comparison. No accuracy claim or trained fraud classifier.

Local API: `POST /api/issue`, `POST /api/verify`, `GET /api/key`, `GET /api/history`, `POST /api/ocr`, `GET /api/health`. Never expose this unauthenticated demo service to the internet. Use only synthetic data; no actual ticket or passenger data.

## Testing

```sh
pip install httpx
python -m unittest discover -s tests -v
```

## Security and deployment gaps

Digital signatures prove integrity of signed data, not that paper cannot be copied. Replays on disconnected devices require later reconciliation. The sample issuer key is intentionally separate from the service's key. A real solution requires authorized issuance, secure hardware-backed keys, rotation and revocation, role-based access, network security, privacy review, independent penetration testing, physical print anti-copy measures and durability trials. Railway approval and official interfaces are not available to this prototype.

## Contribution

Suggestions and tests are welcome. Please report security concerns privately to the repository maintainer rather than publishing exploitable details. No actual passenger data or production credentials should be included.

## Verified demo results

Local environment: 8/8 automated API tests passed, including Tesseract extraction, invalid image handling, signature tampering, wrong issuer, expiry and repeat detection. Published website was manually tested with a signed sample (VALID), repeat scan (DUPLICATE) and modified sample (INVALID). Real mobile camera, offline cold start and railway printing remain unverified.
