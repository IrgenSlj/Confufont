.PHONY: all fonts check board specimens template release
all: fonts check

fonts:
	python3 scripts/build.py

check:
	python3 scripts/check.py

board:
	python3 scripts/coverage.py

specimens: fonts
	python3 scripts/specimen.py

template:
	python3 scripts/make_template.py

release: specimens board
	python3 scripts/build.py --zip
	python3 scripts/check.py
