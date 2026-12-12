PYTHON ?= python

SERVISI := katalog narucivanje placanje client

katalog := 8080 "$(PYTHON) katalog_servis/katalog_servis.py"
narucivanje := 8081 "$(PYTHON) narucivanje_servis/narucivanje_servis.py"
placanje := 8082 "$(PYTHON) placanje_servis/placanje_servis.py"
client := 5174 "npm --prefix react_client run dev -- --strictPort"

.PHONY: all $(SERVISI) databases

all:
	@$(PYTHON) ../pokreni_webshop.py $(foreach servis,$(SERVISI),$($(servis)))

$(SERVISI):
	@$(PYTHON) ../pokreni_webshop.py $($@)

databases:
	$(PYTHON) izradi_baze.py