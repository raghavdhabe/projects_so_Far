import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path
from collections import defaultdict

from docling.document_converter import DocumentConverter
from langchain_core.documents import Document
import torch

def extract_section_aware_documents(pdf_path: str): # extracts pdf by pdf.
    converter = DocumentConverter()
    result = converter.convert(pdf_path)
    doc = result.document
    docs = []
    current_section = "Unknown"
    current_page = None

    buffer = []  # collects text chunks

    def flush():
        """Convert buffer → Document"""
        nonlocal buffer, current_section, current_page

        if not buffer:
            return

        text = "\n".join(buffer).strip()

        if not text:
            buffer = []
            return
        docs.append(
            Document(
                page_content=text,
                metadata={
                    "source": Path(pdf_path).name,
                    "section": current_section,
                    "page": current_page,
                },
            )
        )

        buffer = []

    for item, level in doc.iterate_items():

        if not hasattr(item, "text"):
            continue

        text = item.text.strip()
        if not text:
            continue

        # --- detect page ---
        page_no = None
        if hasattr(item, "prov") and item.prov:
            page_no = item.prov[0].page_no

        # --- detect section headers ---
        label = str(getattr(item, "label", "")).lower()

        is_section = "section" in label and "header" in label

        if is_section:
            # flush previous section block
            flush()

            current_section = text
            current_page = page_no
            continue

        # --- skip junk-like elements ---
        skip_labels = {
            "figure",
            "image",
            "table",
        }

        if any(s in label for s in skip_labels):
            continue

        # --- page boundary handling ---
        if current_page is None:
            current_page = page_no

        if page_no is not None and page_no != current_page:
            # page changed → flush chunk
            flush()
            current_page = page_no

        # --- accumulate text ---
        buffer.append(text)

    # final flush
    flush()

    return docs
