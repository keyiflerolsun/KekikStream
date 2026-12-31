# Projede elle koşulan her şey burada. Çıktı stili dotfiles'ın ~/.local/lib/KekikStil.sh'ı; yoksa ya da eskiyse iner.
SHELL         := /bin/bash
.SHELLFLAGS   := -euo pipefail -c
.DEFAULT_GOAL := help
STIL          := grep -qs '^hedefler()' ~/.local/lib/KekikStil.sh || curl -fsSL --connect-timeout 5 --remove-on-error --create-dirs -o ~/.local/lib/KekikStil.sh https://raw.githubusercontent.com/keyiflerolsun/.dotfiles/master/.dots/.local/lib/KekikStil.sh; source ~/.local/lib/KekikStil.sh

help:
	@$(STIL)
	baslik "KekikStream" "terminalden medya arama ve izleme"
	hedefler Makefile

##@ ÇALIŞTIRMA
run: ## Uygulamayı açar
	@uv run KekikStream

build: ## Yayımlanacak paketi dist/ altına derler
	@uv build

##@ DENEME
test: ## Ağsız testleri koşar
	@uv run python -m unittest discover -s Tests -p "test_*.py"

plugin: ## Tek eklentiyi baştan sona dener: make plugin name=MyPlugin (adsız: ilk eklenti)
	@uv run Tests/Single.py $(name)

validate: ## Eklentilerin her metodunu dener: make validate name=MyPlugin (adsız: hepsi)
	@uv run Tests/Validator.py $(name)

.ONESHELL:
.PHONY: help run build test plugin validate
