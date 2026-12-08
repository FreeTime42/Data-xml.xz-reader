# BUILD: v1.1-exact-contracts-unittest-suite | DATE: 2026-12-08 17:32
# ENCODING: UTF-8 (no BOM)
# CODE: (tests_parsers_v11_verifies_exact_contracts_of_branches_and_test_parse_u8) — Verifies clean_b, get_franchise, extract_branches (anthology, addon, VR, combo packs), p_int, to_mb, and RE_AUTHOR in 2_branches.py and 2_test_parse.py
import os, unittest
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _load(fn):
    sp = spec_from_file_location(fn[:-3], os.path.join(BASE, fn))
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

br = _load('2_branches.py')
tp = _load('2_test_parse.py')

class TestBranchesParser(unittest.TestCase):
    def test_clean_b_strips_editions_and_punctuation(self):
        self.assertEqual(br.clean_b('The Witcher 3: Wild Hunt - GOTY Edition'), 'The Witcher 3 Wild Hunt')
        self.assertEqual(br.clean_b('Cyberpunk 2077: Definitive Edition (2023)'), 'Cyberpunk 2077 2023')

    def test_get_franchise_extracts_series_root(self):
        self.assertEqual(br.get_franchise('Mass Effect: Andromeda'), 'Mass Effect')
        self.assertEqual(br.get_franchise('Half-Life 2'), 'Half Life')

    def test_extract_branches_keeps_anthology_single(self):
        branches, is_pack = br.extract_branches('» · [Антология] S.T.A.L.K.E.R. (Тень Чернобыля, Чистое Небо, Зов Припяти) [L] [RUS / ENG]')
        self.assertEqual(branches, ['Антология: S.T.A.L.K.E.R.'])
        self.assertFalse(is_pack)

    def test_extract_branches_addon_and_vr(self):
        res_rus, pack1 = br.extract_branches('Русификатор текста для Disco Elysium [P] [RUS]')
        self.assertEqual(res_rus, ['Disco Elysium'])
        self.assertFalse(pack1)
        res_vr, pack2 = br.extract_branches('Subnautica [VR] [Repack]')
        self.assertEqual(res_vr, ['Subnautica'])
        self.assertFalse(pack2)

    def test_extract_branches_splits_combo_release(self):
        res, is_pack = br.extract_branches('Portal + Portal 2 [L] [ENG]')
        self.assertEqual(res, ['Portal', 'Portal 2'])
        self.assertTrue(is_pack)

class TestPageParserHelpers(unittest.TestCase):
    def test_p_int_handles_spaces_and_nbsp(self):
        self.assertEqual(tp.p_int('12\xa0345'), 12345)
        self.assertEqual(tp.p_int('  980  '), 980)
        self.assertEqual(tp.p_int('—'), 0)

    def test_to_mb_converts_all_units(self):
        self.assertAlmostEqual(tp.to_mb('2,5', 'GB'), 2560.0)
        self.assertAlmostEqual(tp.to_mb('512', 'MB'), 512.0)
        self.assertAlmostEqual(tp.to_mb('1024', 'KB'), 1.0)
        self.assertAlmostEqual(tp.to_mb('1', 'TB'), 1048576.0)

    def test_author_line_pattern(self):
        self.assertTrue(bool(tp.RE_AUTHOR.match('User_Nick_2025 [1, 2 .. 15]')))
        self.assertFalse(bool(tp.RE_AUTHOR.match('12.5 GB')))
        self.assertFalse(bool(tp.RE_AUTHOR.match('The Witcher 3 [L] [RUS]')))

if __name__ == '__main__':
    unittest.main(verbosity=2)
