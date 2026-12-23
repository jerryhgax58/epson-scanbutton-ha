FROM debian:trixie-slim

ARG BUILD_VERSION=dev
ARG BUILD_ARCH=amd64

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 LANG=C.UTF-8 OMP_THREAD_LIMIT=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 python3-pil python3-pikepdf ocrmypdf ghostscript tzdata ca-certificates \
      tesseract-ocr tesseract-ocr-eng tesseract-ocr-osd \
      tesseract-ocr-chi-tra tesseract-ocr-chi-sim tesseract-ocr-jpn tesseract-ocr-kor \
      tesseract-ocr-deu tesseract-ocr-fra tesseract-ocr-spa tesseract-ocr-ita \
      tesseract-ocr-por tesseract-ocr-nld \
 && rm -rf /var/lib/apt/lists/*

# Fast OCR. The wheels contain the PP-OCR models, so the app never downloads anything.
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3-pip \
 && pip install --break-system-packages --no-cache-dir --only-binary :all: \
      rapidocr==3.10.1 onnxruntime==1.32.0 opencv-python-headless==5.1.0.95 \
 && apt-get purge -y --auto-remove python3-pip \
 && rm -rf /var/lib/apt/lists/*

COPY app /app
COPY LICENSE NOTICE /app/
WORKDIR /app
CMD ["python3", "/app/main.py"]

LABEL io.hass.version="${BUILD_VERSION}" io.hass.type="app" io.hass.arch="${BUILD_ARCH}"
