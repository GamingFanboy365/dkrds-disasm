# Diddy Kong Racing DS disassembly
#   make            build + verify every version that has a baserom
#   make VER=usa    one version
#   make extract    (re)extract baseroms into build/<ver>/extract
#   make progress   recompute the completion numbers in README.md
#   make assets     unpack every asset (PNG/glTF/OBJ/WAV/...) into build/<ver>/assets

PYTHON ?= python3
ALL_VERS := usa eur demo proto
VERS := $(foreach v,$(ALL_VERS),$(if $(wildcard baserom/baserom_$(v).*),$(v)))
ifdef VER
VERS := $(VER)
endif

ROM_usa   := dkrds_usa.nds
ROM_eur   := dkrds_eur.nds
ROM_demo  := dkrds_demo.nds
ROM_proto := dkrds_proto.bin

.PHONY: all extract progress assets clean $(VERS)

all: $(VERS)

$(VERS): %: build/%/extract/layout.json
	$(PYTHON) tools/verify.py $*
	$(PYTHON) tools/rombuild.py $* build/$*/$(ROM_$*) $$($(PYTHON) tools/overrides.py $*)

build/%/extract/layout.json:
	$(PYTHON) tools/extract.py $*

extract:
	$(PYTHON) tools/extract.py $(VERS)

progress:
	$(PYTHON) tools/progress.py

assets:
	$(foreach v,$(filter usa eur,$(VERS)),$(PYTHON) tools/extract_assets.py $(v);)

clean:
	rm -rf build
