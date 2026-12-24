import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import brands_match  # noqa: E402


def _ent(slug, legal, name="", lei="", home="ES", es=True):
    return {
        "slug": slug,
        "l": legal,
        "n": name or legal,
        "lei": lei,
        "h": home,
        "es": es,
        "brands": [],
    }


def _brand(name, legal_names=(), leis=(), cat="exchange"):
    b = {
        "brand": name,
        "category": cat,
        "legalNames": list(legal_names),
        "source": "test",
        "note": "",
    }
    if leis:
        b["leis"] = list(leis)
    return b


class BrandMatchTests(unittest.TestCase):
    def test_trailing_whitespace_still_matches_trading_212(self):
        ents = [_ent("trading-212-markets-ltd", "Trading 212 Markets Ltd", lei="21380045KC28948FNE32", home="CY")]
        cfg = [_brand("Trading 212", legal_names=["Trading 212 Markets Ltd "], cat="bróker")]
        brands, unresolved, _ = brands_match.resolve_brands(cfg, ents)
        self.assertEqual(unresolved, [])
        self.assertEqual(brands[0]["status"], "ok")
        self.assertEqual(brands[0]["e"], ["trading-212-markets-ltd"])

    def test_punctuation_drift_still_matches_robinhood(self):
        ents = [_ent("robinhood-europe-uab", "Robinhood Europe, UAB", lei="254900GTP4UXQO1UMI36", home="LT")]
        cfg = [_brand("Robinhood", legal_names=["Robinhood Europe UAB"], cat="bróker")]
        brands, unresolved, _ = brands_match.resolve_brands(cfg, ents)
        self.assertEqual(unresolved, [])
        self.assertEqual(brands[0]["status"], "ok")
        self.assertEqual(brands[0]["e"], ["robinhood-europe-uab"])

    def test_lei_resolution_survives_full_legal_rename(self):
        ents = [_ent("nueva-razon-social", "Nueva Razón Social S.A.", lei="254900GTP4UXQO1UMI36", home="LT")]
        cfg = [_brand("Robinhood", leis=["254900GTP4UXQO1UMI36"], cat="bróker")]
        brands, unresolved, _ = brands_match.resolve_brands(cfg, ents)
        self.assertEqual(unresolved, [])
        self.assertEqual(brands[0]["e"], ["nueva-razon-social"])

    def test_unresolved_legal_name_reports_fix_and_suggestion(self):
        ents = [_ent("coinbase-luxembourg-s-a", "Coinbase Luxembourg S.A.", lei="984500F14CA4571AAC11", home="LU")]
        cfg = [_brand("Coinbase", legal_names=["Coinbase Luxembourgg S.A."])]
        _, unresolved, _ = brands_match.resolve_brands(cfg, ents)
        self.assertEqual(len(unresolved), 1)
        msgs = brands_match.format_unresolved(unresolved)
        self.assertIn("Coinbase", msgs[0])
        self.assertIn("Coinbase Luxembourg S.A.", msgs[0])
        self.assertIn("984500F14CA4571AAC11", msgs[0])
        self.assertIn("data/brands.json", msgs[0])

    def test_verify_build_catches_silent_drop(self):
        cfg = [_brand("Robinhood", legal_names=["Robinhood Europe UAB"], cat="bróker")]
        broken_build = {
            "ents": [_ent("robinhood-europe-uab", "Robinhood Europe, UAB", lei="254900GTP4UXQO1UMI36", home="LT")],
            "brands": [{"b": "Robinhood", "e": [], "status": "nofigura"}],
        }
        errs = brands_match.verify_build_brands(cfg, broken_build)
        self.assertEqual(len(errs), 1)
        self.assertIn("Robinhood", errs[0])
        self.assertIn("Robinhood Europe, UAB", errs[0])

    def test_detects_unlinked_brands_now_in_esma_without_wallet_noise(self):
        ents = [
            _ent("venga-europe-s-l", "VENGA EUROPE S.L.", name="VENGA", lei="95980000000000000001"),
            _ent("capital-wallet-greece-s-a", "CAPITAL WALLET GREECE S.A.", name="CAPITAL WALLET", home="GR"),
        ]
        cfg = [
            _brand("Venga", legal_names=[]),
            _brand("Trust Wallet", legal_names=[], cat="wallet"),
            _brand("Pocket Bitcoin", legal_names=[], cat="compra/rampa/app"),
        ]
        _, unresolved, unlinked = brands_match.resolve_brands(cfg, ents)
        self.assertEqual(unresolved, [])
        self.assertEqual([u["brand"] for u in unlinked], ["Venga"])

    def test_repo_brands_json_has_zero_unresolved_references(self):
        brands_cfg = json.loads((ROOT / "data/brands.json").read_text(encoding="utf-8"))["brands"]
        build_data = json.loads((ROOT / "data/build.json").read_text(encoding="utf-8"))
        ents = [dict(e, brands=[]) for e in build_data["ents"]]
        self.assertEqual(brands_match.validate_brands_schema(brands_cfg), [])
        brands, unresolved, unlinked = brands_match.resolve_brands(brands_cfg, ents)
        self.assertEqual(unresolved, [], "\n".join(brands_match.format_unresolved(unresolved)))
        bitget = next(b for b in brands if b["b"] == "Bitget")
        self.assertEqual(bitget["e"], ["bitget-eu-gmbh"])
        self.assertEqual(bitget["status"], "ok")
        self.assertNotIn("Bitget", [u["brand"] for u in unlinked])

    def test_refresh_uses_brands_match_and_no_raw_byl_drop(self):
        src = (ROOT / "scripts/refresh.py").read_text(encoding="utf-8")
        self.assertIn("from brands_match import resolve_brands", src)
        self.assertNotIn("if l.lower() in byL", src)


if __name__ == "__main__":
    unittest.main()
