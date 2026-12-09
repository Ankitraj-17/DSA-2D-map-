PYTHON := python3

.PHONY: all run plots pdfs clean

all: run plots pdfs

run:
	$(PYTHON) src/main.py

plots:
	$(PYTHON) src/plot_results.py

pdfs:
	$(PYTHON) docs/generators/build_design_doc_pdf.py
	$(PYTHON) docs/generators/build_report_pdf.py

clean:
	rm -rf __pycache__ src/__pycache__ docs/__pycache__ docs/generators/__pycache__
