# AST-Based Mutation Engine: Design and Engineering Verification

Author: Amirhossein Goudarzi

Project: TestQuality Lab (TQL-001)  
Research field: Empirical Software Engineering  
Date: 2026-12-14  
Document version: 1.0  
Status: Candidate generation prototype; execution and pilot pending

## 1. Objective

The generator produces first-order syntactic mutants for the three deterministic Python benchmark modules. It supports RQ1–RQ3 by providing a common candidate population independent of test-suite outcomes. It is a restricted research prototype, not a general-purpose mutation testing tool.

## 2. Operator specification

| Category | Replacement mapping |
| --- | --- |
| Boundary | `<` ↔ `<=`; `>` ↔ `>=` |
| Equality | `==` ↔ `!=` |
| Arithmetic | `+` ↔ `-`; `*` ↔ `//` (binary and augmented assignments) |
| Boolean | `and` ↔ `or` |
| Constant | Integer literal AST value n → n + 1 (excluding bool) |

Each candidate replaces exactly one AST field or node in a fresh copy of the original tree. Chained comparisons expose separate operator sites; a multi-operand Boolean operation is one AST site. Negative literals may be represented by a unary operation around an integer constant, so the constant operator changes the inner literal, not necessarily the signed value by +1. No explicit membership, identity or unary operator replacement is implemented. Only bodies of top-level functions are traversed; nested definitions, lambdas, signatures and module-level code are excluded. Imports and other files are not mutated. These mappings operationalize the categories proposed in EXPERIMENTAL_PROTOCOL.md.

## 3. Identity and validation

The SHA-256 fingerprint of UTF-8 source with normalized line endings, module name, AST path, category and original/replacement AST expressions determine each mutant ID. Location is a one-based line and zero-based AST byte column. The altered AST is compared structurally with the original and earlier candidates; unchanged or duplicate trees are excluded. Each candidate is compiled and serialized using `ast.unparse`, then reparsed and checked for structural equality and compilation. `ELIGIBLE` denotes successful construction only. `INVALID` and `DUPLICATE` denote construction exclusions. Runtime errors, equivalence, timeouts and detection are not assessed by the generator.

A candidate manifest can be exported for review. A provisional sample is selected from eligible IDs in stable sorted order with seed 4242 and a cap of 30 per module. The sample must be frozen with the source revision, exact Python version and protocol after pilot validation; seed alone is insufficient for long-term reproduction. The generator does not write to the original sources or execute candidate code. The execution runner will be implemented separately.

## 4. Engineering verification

The nine new unittest methods check operator categories, stable identifiers and normalized line endings, source-version identity, one-edit behavior, chained comparison sites, mutation scope, known detectable and non-detecting inputs on a toy function, deterministic sampling, and compilation/deduplication/source preservation for the actual benchmark modules.

From the repository root:

```text
python scripts/verify-development.py
python scripts/inspect-mutants.py
```

An optional new output directory argument to the inspection script exports one JSON candidate manifest per module; existing manifest files are never overwritten. This is engineering evidence, not the main experimental dataset.

## 5. Limitations and next steps

AST serialization reformats source, discards comments, and may change line locations; source coverage must therefore be measured on original modules rather than mapped from regenerated text. Compilation does not imply semantic validity. Possible equivalent mutants remain candidates unless equivalence is independently justified. Operator selection and synthetic benchmark scope limit external validity. No mutation score, runtime comparison, or hypothesis outcome can be inferred from candidate counts.

The next milestone will implement isolated execution, specification-derived outcome comparison, explicit timeout/error handling and a pilot before freezing main experiment inputs and mutant populations. Coverage measurement is a separate checklist item. The Mutation testing checklist item is not complete until execution and validation are available.

## Technical reference

Python 3.12 AST documentation: https://docs.python.org/3.12/library/ast.html
