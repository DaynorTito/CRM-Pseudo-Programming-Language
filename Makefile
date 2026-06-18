
PY := PYTHONPATH=src python3
SRC := src
OUT := output
WEB := web
DIST := dist
PROGRAM := $(SRC)/example.crm

# development: run on the dev machine, no compiler needed 

# Run the interpreter and print the execution trace.
interpret:
	$(PY) $(SRC)/interpreter.py $(PROGRAM)

# Transpile the .crm program to C (constant folding included).
transpile:
	@mkdir -p $(OUT)
	$(PY) $(SRC)/transpiler.py $(PROGRAM) $(OUT)/example.c

# production / distribution needs emscripten (emcc) -----

# Compile the generated C to WebAssembly + JS glue.
wasm: transpile
	@mkdir -p $(OUT)
	emcc $(OUT)/example.c -o $(OUT)/example.js

# Full flow, then collect the production artifacts in dist/.
build: interpret transpile wasm
	@mkdir -p $(DIST)
	cp $(WEB)/index.html $(DIST)/
	cp $(OUT)/example.js $(DIST)/
	cp $(OUT)/example.wasm $(DIST)/
	@echo "dist/ ready. Serve it with: python3 -m http.server --directory $(DIST) 8000"

clean:
	rm -f $(OUT)/example.c $(OUT)/example.js $(OUT)/example.wasm
	rm -rf $(DIST)
	@echo "cleaned generated artifacts"

.PHONY: interpret transpile wasm build clean
