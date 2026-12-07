SRC_PATH = ./klefki

dev-install:
	pip install -e ".[dev,shell,notes]"

test:
	pytest -sv -n auto

debug:
	pytest -sv --pdb

build:
	python -m build

upload:
	python -m build
	twine check dist/*
	twine upload dist/*
