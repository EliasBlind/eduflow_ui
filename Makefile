PROTO_DIR = proto
GEN_DIR = gen
PROTOS = $(shell find $(PROTO_DIR) -name "*.proto")
VENV_NAME = .venv

.PHONY: all clean gen install venv_create run

gen: clean
	mkdir -p $(GEN_DIR)
	@for proto in $(PROTOS); do \
		echo "Compiling $$proto..."; \
		./$(VENV_NAME)/bin/python -m grpc_tools.protoc \
			-I. \
			--python_out=$(GEN_DIR) \
			--pyi_out=$(GEN_DIR) \
			--grpc_python_out=$(GEN_DIR) \
			$$proto; \
	done
	@# Create __init__.py files to make proto a proper package
	@find $(GEN_DIR)/proto -type d -exec touch {}/__init__.py \;
	@echo "Done! Structure preserved in $(GEN_DIR)/"


install:
	@echo "Checking virtual environment..."
	@if [ ! -d "$(VENV_NAME)" ]; then \
		echo "Creating virtual environment..."; \
		python3 -m venv $(VENV_NAME); \
	fi
	@echo "Installing dependencies..."
	@./$(VENV_NAME)/bin/pip install --upgrade pip
	@./$(VENV_NAME)/bin/pip install -r requirements.txt
	@echo "Installation complete!"

venv_create:
	@echo "Checking virtual environment..."
	@if [ ! -d "$(VENV_NAME)" ]; then \
		echo "Creating virtual environment..."; \
		python3 -m venv $(VENV_NAME); \
	fi

run:
	@echo "Starting Streamlit application..."
	@PYTHONPATH=$(GEN_DIR) ./$(VENV_NAME)/bin/streamlit run app.py
clean:
	rm -rf $(GEN_DIR)
