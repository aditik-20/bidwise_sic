BIDWISE • LOCAL TENDER DESK
Windows: extract this entire folder. Install Python 3.11 or 3.12 with Add Python to PATH enabled. Double-click Start.cmd. The first launch needs internet. Keep the terminal open while using the app.
Mac/Linux: from this folder run python3 -m venv .venv then source .venv/bin/activate then python -m pip install -r requirements.txt then python -m streamlit run app.py

DEMO
No extra files needed. The pilot library includes 21 sets of ranked passages plus two notice cases. Choose Ask BidWise, click Find evidence. For Smart Access try "What deadline extension was announced?" or "What is the EMD amount?" Open Eligibility check and choose Required. The example budget is 15,000 rupees short. Update Document checklist and export a printable HTML report. Save as PDF from browser Print.
For the turnover example search GEM/2026/B/8248998 in Tender explorer. Select Review and Find evidence.
The pilot uses local keyword search, field extraction and saved adapter drafts only on matching pilot questions. It does not run a live language model. Source links require internet. Additional uploads are text PDFs, searched locally without OCR. The session resets when reloaded. Reports may contain sensitive information.

FULL INDEX (optional)
Extract your own trusted BidWise_13_Handoff_Fixed.zip into the folder called handoff beside app.py. Make sure handoff/evidence.jsonl is directly inside it. Restart the app. The CPU mode uses the indexed text and groups documents by tender ID, or by document when missing. No GPU needed. It may use several hundred MB of memory.
For optional live hybrid search and QLoRA use a compatible NVIDIA CUDA machine, preferably Linux. Install matching CUDA PyTorch and the handoff requirements in a compatible environment with Streamlit and pypdf. The Colab pins may need adjustment on Windows. Select a tender with an ID and enable the GPU checkbox in Ask BidWise. Public weights require internet on first use. This mode imports your Python handoff and has not been tested with your local package. Use privately with one user only.
Recorded changes are from the four saved pilot notices. Company routes and prefilled checklist apply only to Smart Access. Other documents support manual lists. Any answers are for preliminary review only. Check live amendments, exemption rules and all source documents before bidding.
