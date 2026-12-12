PYTHON ?= python

SERVISI := katalog narucivanje placanje client
PROTO := protokoli/placanje.proto
PRIPREMI_PROTO := $(PYTHON) pripremi_proto.py

katalog := 8280 "$(PYTHON) katalog_servis/katalog_servis.py"
narucivanje := 8281 "$(PYTHON) narucivanje_servis/narucivanje_servis.py"
placanje := 8282,50051 "$(PYTHON) placanje_servis/placanje_servis.py"
client := 8000 "cmd /c npm --prefix react_client run build && if not exist .nginx mkdir .nginx && nginx.exe -e stderr -p . -c nginx.conf -g \"daemon off;\""

.PHONY: all $(SERVISI) databases grpc gateway proto setup

all:
	@$(PYTHON) ../pokreni_webshop.py --priprema "$(PRIPREMI_PROTO)" $(foreach servis,$(SERVISI),$($(servis)))

katalog client:
	@$(PYTHON) ../pokreni_webshop.py $($@)

narucivanje placanje:
	@$(PYTHON) ../pokreni_webshop.py --priprema "$(PRIPREMI_PROTO)" $($@)

grpc: placanje

gateway: client

proto:
	@$(PYTHON) pripremi_proto.py

setup:
	npm --prefix react_client ci
	"$(MAKE)" proto PYTHON="$(PYTHON)"

databases:
	$(PYTHON) izradi_baze.py