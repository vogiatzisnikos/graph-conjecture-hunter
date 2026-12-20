PYTHON  ?= python3.14
VENV    := .venv
PY      := $(VENV)/bin/python

.PHONY: setup test verify benchmark-cx search-trees search-graphs demo bench clean

## Create the venv and install the pinned dependencies.
setup: $(VENV)/.installed
$(VENV)/.installed: requirements.txt
	$(PYTHON) -m venv $(VENV)
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt
	touch $@

## Regression tests (verifier, graph6 codec, float vs exact registry, CLI).
test: setup
	$(PY) -m pytest

## Re-verify every stored counterexample from scratch (exact; exit != 0 on any mismatch).
verify: setup
	$(PY) -m verify --all

## (Re)create the stored benchmark counterexamples for Graffiti 197 (C16, C17, C21).
benchmark-cx: setup
	printf '%s\n' 'OhCGGC@?G?_@?@??_?K?@' 'PhCGGC@?G?_@?@??_?G?@_?C' 'ThCGGC@?G?_@?@??_?G?@??C??G??G??E??@' \
	  > $(VENV)/benchmark_197.g6
	$(PY) -m verify $(VENV)/benchmark_197.g6 --conjecture graffiti_197 --write

## Complete search for the main target over all trees (rigorous float filter + exact verification).
## Usage: make search-trees N_MIN=4 N_MAX=24   (results in results/radenkovic_gutman_complete.{jsonl,md})
N_MIN ?= 4
N_MAX ?= 18
search-trees: setup
	$(PY) -m pipeline.complete_trees --n-min $(N_MIN) --n-max $(N_MAX)

## Complete search for the Graffiti sweep candidates over all graphs; geng runs once and every graph is
## checked against all three conjectures. Usage: make search-graphs N_MIN=2 N_MAX=10
## (results in results/graffiti_<id>_complete.{jsonl,md})
search-graphs: setup
	$(PY) -m pipeline.complete_graphs graffiti_129 graffiti_698 graffiti_143 --n-min $(N_MIN) --n-max $(N_MAX)

demo:
	@echo "Phase 3 (live visualisation) is not implemented yet." && exit 1

bench:
	@echo "Phase 4 (benchmarks) is not implemented yet." && exit 1

clean:
	rm -rf .pytest_cache
	find . -name __pycache__ -type d -prune -not -path './$(VENV)/*' -exec rm -rf {} +
