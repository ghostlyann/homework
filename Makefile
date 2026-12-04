PYTHON ?= python3
export PYTHONPATH := src

.PHONY: install test run

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m unittest discover -s tests -v

# make run IN=examples/server.cfg OUT=out.xml
run:
	$(PYTHON) -m cfg2xml -i $(IN) -o $(OUT)
