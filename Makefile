PYTHON := python3

.PHONY: all run plots pdfs clean

all: run plots pdfs

run:
	$(PYTHON) main.py

plots:
	$(PYTHON) plot_results.py

pdfs:
	$(PYTHON) docs/build_report_pdf.py
	$(PYTHON) docs/build_slides_pdf.py

clean:
	rm -rf __pycache__
