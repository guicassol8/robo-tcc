# Usa o .venv do repo quando existe (make setup cria).
PY ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
V ?=
# Script de ativação do ESP-IDF instalado pelo EIM; usado só se idf.py não estiver no PATH.
IDF_ACTIVATE ?= $(lastword $(sort $(wildcard $(HOME)/.espressif/tools/activate_idf_v6.0*.sh)))

.PHONY: setup check cad cad-build cad-check renders coupons protocol protocol-check pins pins-check fw-test fw-build mw-test release-print

setup:
	test -d .venv || python3 -m venv .venv
	.venv/bin/python -m pip install -r requirements.txt
	cd middleware && npm ci

check: protocol-check pins-check fw-test mw-test cad-check

cad: cad-build cad-check renders

cad-build:
	$(PY) cad/build.py

cad-check:
	$(PY) cad/checks.py

renders: cad-build
	$(PY) cad/render.py

coupons:
	$(PY) cad/build.py --coupons

protocol:
	$(PY) protocol/gen.py

protocol-check:
	$(PY) protocol/gen.py --check

pins:
	$(PY) tools/pinout.py

pins-check:
	$(PY) tools/pinout.py --check

fw-test:
	mkdir -p build
	gcc -std=c11 -Wall -Wextra -Werror \
		-Ifirmware/components/protocol/include -Ifirmware/components/epoch/include \
		firmware/components/epoch/epoch.c firmware/test_host/test_epoch.c -o build/test_epoch
	./build/test_epoch

fw-build:
	@if command -v idf.py >/dev/null; then cd firmware && idf.py build; \
	elif [ -n "$(IDF_ACTIVATE)" ]; then bash -c '. "$(IDF_ACTIVATE)" >/dev/null && cd firmware && idf.py build'; \
	else echo "ESP-IDF v6.0 não encontrado. Instale com: eim install -i v6.0.3 -t esp32s3"; exit 1; fi

mw-test:
	cd middleware && npm run typecheck && npm test

release-print: cad-build
	@test -n "$(V)" || (echo "use: make release-print V=v0.2" && exit 1)
	mkdir -p print/$(V)
	cp cad/out/print_*.stl print/$(V)/
	cp third_party/mdd32-bot/MDD32_Bot-Wheel.stl print/$(V)/mdd32_roda.stl
	cp third_party/mdd32-bot/MDD32_Bot-Tire.stl print/$(V)/mdd32_pneu_TPU.stl
	cp cad/renders/mesas_a1mini.png print/$(V)/
	@echo "liberado em print/$(V); escreva print/$(V)/README.md com o que mudou"
