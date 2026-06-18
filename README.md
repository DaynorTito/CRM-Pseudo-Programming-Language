# CRM Languaje Programming

The goal of the project is to put into practice and gain a thorough understanding of the inner workings of programming languages.

By creating a program transpiler, an interpreter, and an application of the language in WebAssembly, we can see how other languages work to convert programs into machine code that computers can understand.

A new pseudo-programming language was created based on the video game Clash Royale, featuring statements or reserved keywords for actions that can be performed within the game.

Similarly, a package manager was configured so that the project can be set up using a single command.

The syntax is defined in the following table, which lists the only instructions allowed in this language-

| Concept | CRM Keyword | Syntax | Meaning in Clash Royale |
|----------|------------|---------|-------------------------|
| Assignment | `DEPLOY` | `DEPLOY x = <expr>` | Deploy a card with a value into the game |
| Console Output | `EMOTE` | `EMOTE <expr>` | Emotes are how you communicate during a match |
| Open Loop (Label) | `SIEGE` | `SIEGE <label>` | Start a siege identified by a name |
| Close Loop (Jump Back if Condition Holds) | `RALLY` | `RALLY <label> <cond>` | Regroup and return to the siege if the battle continues |
| Open Conditional | `PUNISH` | `PUNISH <cond>` | Punish when a condition is met |
| Close Conditional | `RETREAT` | `RETREAT` | Retreat and close the punishment block |

## Layout

    src/        front-end (crm_core), interpreter, transpiler, example.crm
    output/     generated C, readable WAT reference, generated wasm
    web/        index.html that loads the wasm in a browser
    dist/       production bundle (created by make build)

## Run

    make interpret    run the interpreter and print the trace
    make transpile    generate output/example.c
    make wasm         compile the C to wasm (needs emscripten)
    make build        run everything and bundle dist/
    make clean        remove generated files

Serve the browser demo:

    python3 -m http.server --directory dist 8000

