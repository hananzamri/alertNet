PYTHON ?= python3

.PHONY: help install server monitor receiver test integration-test clean

help:
	@echo "AlertNet commands:"
	@echo "  make install           Install Python dependencies"
	@echo "  make server            Start the central server"
	@echo "  make monitor           Start the monitoring client"
	@echo "  make receiver          Start the receiver dashboard"
	@echo "  make test              Run unit tests"
	@echo "  make integration-test  Run HTTP integration tests"
	@echo "  make clean             Remove Python cache files"

install:
	$(PYTHON) -m pip install -r requirements.txt

server:
	$(PYTHON) -m server.http_server

monitor:
	$(PYTHON) -m client.monitor $(ARGS)

receiver:
	$(PYTHON) -m client.receiver $(ARGS)

test:
	$(PYTHON) -m pytest -v

integration-test:
	$(PYTHON) -m tools.test_http_client

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
