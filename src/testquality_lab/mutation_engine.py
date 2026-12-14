"""Deterministic first-order AST mutation generation; no mutant execution."""
from __future__ import annotations

import ast
import copy
import hashlib
import random
from dataclasses import dataclass
from typing import Iterator

Step = tuple[str, int | None]
Path = tuple[Step, ...]

_COMPARE = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE,
            ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
_ARITHMETIC = {ast.Add: ast.Sub, ast.Sub: ast.Add,
               ast.Mult: ast.FloorDiv, ast.FloorDiv: ast.Mult}
_BOOLEAN = {ast.And: ast.Or, ast.Or: ast.And}


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _normalized(source: str) -> str:
    return source.replace('\r\n', '\n').replace('\r', '\n')


def _dump(node: ast.AST) -> str:
    return ast.dump(node, include_attributes=False)


def _walk(node: ast.AST, path: Path) -> Iterator[tuple[ast.AST, Path]]:
    # Do not descend into nested definitions, decorators or annotations.
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
        return
    yield node, path
    for field, value in ast.iter_fields(node):
        if isinstance(value, ast.AST):
            yield from _walk(value, path + ((field, None),))
        elif isinstance(value, list):
            for index, child in enumerate(value):
                if isinstance(child, ast.AST):
                    yield from _walk(child, path + ((field, index),))


def _sites(tree: ast.Module):
    for i, function in enumerate(tree.body):
        if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for j, statement in enumerate(function.body):
            for node, path in _walk(statement, (('body', i), ('body', j))):
                if isinstance(node, ast.Compare):
                    for k, op in enumerate(node.ops):
                        replacement = _COMPARE.get(type(op))
                        if replacement:
                            category = 'equality' if isinstance(op, (ast.Eq, ast.NotEq)) else 'boundary'
                            yield node, path + (('ops', k),), category, op, replacement()
                elif isinstance(node, (ast.BinOp, ast.AugAssign)):
                    replacement = _ARITHMETIC.get(type(node.op))
                    if replacement:
                        yield node, path + (('op', None),), 'arithmetic', node.op, replacement()
                elif isinstance(node, ast.BoolOp):
                    replacement = _BOOLEAN.get(type(node.op))
                    if replacement:
                        yield node, path + (('op', None),), 'boolean', node.op, replacement()
                elif isinstance(node, ast.Constant) and type(node.value) is int:
                    yield node, path, 'constant', node, ast.copy_location(ast.Constant(node.value + 1), node)


def _replace(tree: ast.AST, path: Path, replacement: ast.AST) -> None:
    parent = tree
    for field, index in path[:-1]:
        value = getattr(parent, field)
        parent = value if index is None else value[index]
    field, index = path[-1]
    if index is None:
        setattr(parent, field, replacement)
    else:
        getattr(parent, field)[index] = replacement


@dataclass(frozen=True)
class Mutant:
    mutant_id: str
    module: str
    source_fingerprint: str
    operator: str
    location: str
    ast_path: Path
    original_expression: str
    replacement_expression: str
    validation_status: str
    exclusion_reason: str
    mutant_fingerprint: str
    source: str | None


def generate_mutants(module: str, source: str) -> tuple[Mutant, ...]:
    """Return all candidates, including construction exclusions, in stable ID order."""
    source = _normalized(source)
    tree = ast.parse(source)
    compile(tree, module, 'exec')
    fingerprint = _sha(source)
    original_dump = _dump(tree)
    seen = {original_dump}
    result = []
    for node, path, category, old, new in _sites(tree):
        old_text, new_text = _dump(old), _dump(new)
        mutant_id = _sha(repr((module, fingerprint, path, category, old_text, new_text)))
        altered = copy.deepcopy(tree)
        _replace(altered, path, copy.deepcopy(new))
        ast.fix_missing_locations(altered)
        canonical = _dump(altered)
        status, reason, rendered = 'ELIGIBLE', '', None
        if canonical in seen:
            status, reason = 'DUPLICATE', 'Identical AST to original or earlier candidate'
        else:
            try:
                compile(altered, module, 'exec')
                rendered = ast.unparse(altered) + '\n'
                reparsed = ast.parse(rendered)
                if _dump(reparsed) != canonical:
                    raise ValueError('AST changed during serialization')
                compile(rendered, module, 'exec')
            except (SyntaxError, ValueError, TypeError, OverflowError) as exc:
                status, reason, rendered = 'INVALID', str(exc), None
            else:
                seen.add(canonical)
        result.append(Mutant(mutant_id, module, fingerprint, category,
                             f'{node.lineno}:{node.col_offset}', path,
                             old_text, new_text, status, reason,
                             _sha(canonical), rendered))
    return tuple(sorted(result, key=lambda m: m.mutant_id))


def select_mutants(candidates: tuple[Mutant, ...], limit: int = 30,
                   seed: int = 4242) -> tuple[Mutant, ...]:
    """Select eligible candidates for one module; never use suite outcomes."""
    if type(limit) is not int or limit < 0 or type(seed) is not int:
        raise ValueError('Invalid sampling parameters')
    if len({(m.module, m.source_fingerprint) for m in candidates}) > 1:
        raise ValueError('Select candidates from one module revision at a time')
    if len({m.mutant_id for m in candidates}) != len(candidates):
        raise ValueError('Duplicate candidate IDs')
    eligible = sorted((m for m in candidates if m.validation_status == 'ELIGIBLE'),
                      key=lambda m: m.mutant_id)
    if len(eligible) <= limit:
        return tuple(eligible)
    chosen = random.Random(seed).sample(eligible, limit)
    return tuple(sorted(chosen, key=lambda m: m.mutant_id))
