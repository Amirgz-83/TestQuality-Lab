import ast
import unittest
from pathlib import Path
from testquality_lab.mutation_engine import generate_mutants, select_mutants

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / 'src' / 'testquality_lab' / 'benchmark'
SOURCE = '''\ndef f(x, y):\n    if x >= 10 and x != y:\n        return x + y\n    return 0\n'''


class MutationEngineTests(unittest.TestCase):
    def test_operator_categories(self):
        mutants = generate_mutants('fixture', SOURCE)
        self.assertEqual({m.operator for m in mutants},
                         {'boundary', 'equality', 'boolean', 'arithmetic', 'constant'})

    def test_stable_identifiers_and_line_endings(self):
        a = generate_mutants('fixture', SOURCE)
        self.assertEqual(a, generate_mutants('fixture', SOURCE.replace('\n', '\r\n')))
        self.assertEqual(len(a), len({m.mutant_id for m in a}))

    def test_source_revision_identity(self):
        a = generate_mutants('fixture', SOURCE)
        b = generate_mutants('fixture', SOURCE + '# revision\n')
        self.assertFalse({m.mutant_id for m in a} & {m.mutant_id for m in b})

    def test_exactly_one_ast_edit(self):
        def difference(a, b):
            if type(a) is not type(b):
                return 1
            if isinstance(a, ast.AST):
                return sum(difference(getattr(a, k), getattr(b, k)) for k in a._fields)
            if isinstance(a, list):
                return sum(map(lambda p: difference(*p), zip(a, b))) if len(a) == len(b) else 1
            return int(a != b)
        for mutant in generate_mutants('fixture', SOURCE):
            self.assertEqual(mutant.validation_status, 'ELIGIBLE')
            self.assertEqual(difference(ast.parse(SOURCE), ast.parse(mutant.source)), 1)

    def test_chained_comparison_sites(self):
        mutants = generate_mutants('fixture', 'def f(x):\n    return 0 < x <= 10\n')
        boundaries = [m for m in mutants if m.operator == 'boundary']
        self.assertEqual(len(boundaries), 2)
        self.assertNotEqual(boundaries[0].ast_path, boundaries[1].ast_path)

    def test_scope_and_boolean_constants(self):
        source = 'LIMIT = 5\ndef f(x: 7 = 8):\n    return True\n'
        self.assertEqual(generate_mutants('fixture', source), ())

    def test_known_boundary_mutant(self):
        source = 'def f(x):\n    return x >= 10\n'
        mutant = next(m for m in generate_mutants('fixture', source) if m.operator == 'boundary')
        original, altered = {}, {}
        exec(source, original)
        exec(mutant.source, altered)
        self.assertNotEqual(original['f'](10), altered['f'](10))
        self.assertEqual(original['f'](11), altered['f'](11))

    def test_sampling(self):
        mutants = generate_mutants('fixture', SOURCE)
        a = select_mutants(mutants, 3, 4242)
        self.assertEqual(a, select_mutants(tuple(reversed(mutants)), 3, 4242))
        self.assertEqual(len(a), 3)
        self.assertEqual(select_mutants(mutants, 0), ())
        self.assertEqual(select_mutants(mutants, 100), mutants)
        with self.assertRaises(ValueError):
            select_mutants(mutants, -1)
        with self.assertRaises(ValueError):
            select_mutants(mutants + mutants)

    def test_actual_benchmark_candidates(self):
        for name in ('validator', 'pricing', 'intervals'):
            file = BENCHMARK / (name + '.py')
            before = file.read_bytes()
            mutants = generate_mutants(name, file.read_text(encoding='utf-8'))
            self.assertTrue(mutants)
            eligible = [m for m in mutants if m.validation_status == 'ELIGIBLE']
            self.assertTrue(eligible)
            self.assertEqual(len({m.mutant_fingerprint for m in eligible}), len(eligible))
            self.assertEqual(len(select_mutants(mutants)), min(30, len(eligible)))
            for mutant in eligible:
                compile(mutant.source, str(file), 'exec')
            self.assertEqual(file.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
