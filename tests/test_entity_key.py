import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import entity_key  # noqa: E402


def load_snap(stem):
    return json.loads((ROOT / "data/snapshots" / f"{stem}.json").read_text(encoding="utf-8"))["items"]


def legacy_split(prev, nxt):
    """La comparación vieja: dict por la clave en bruto. Parte en dos al mismo proveedor si el LEI cambia de formato."""
    def key(x):
        return (x.get("lei") or "").strip().upper() or "name:" + entity_key.norm_name(x.get("legalName") or "")
    A, B = {}, {}
    for x in prev:
        A[key(x)] = x
    for x in nxt:
        B[key(x)] = x
    removed = [A[k] for k in A if k not in B]
    added = [B[k] for k in B if k not in A]
    return removed, added


class EntityKeyTests(unittest.TestCase):
    def test_lei_repair_is_not_a_removal(self):
        cases = (
            ("2026-07-13", "2026-07-23", "Belayer"),
            ("2026-08-10", "2026-08-17", "BASQUE PAY"),
            ("2026-10-07", "2026-10-16", "BCASH"),
            ("2026-10-07", "2026-10-16", "WEB3"),
            ("2026-10-07", "2026-10-16", "PROSEGUR"),
            ("2026-10-07", "2026-10-16", "Ramp Swaps"),
            ("2026-10-06", "2026-10-07", "WEB3"),
        )
        for a, b, name in cases:
            prev, nxt = load_snap(a), load_snap(b)
            old = entity_key.identity_churn(*legacy_split(prev, nxt))
            self.assertTrue(any(name.lower() in m.lower() for m in old), (a, b, name, old))
            _pairs, removed, added = entity_key.diff_providers(prev, nxt)
            new = entity_key.identity_churn(removed, added)
            self.assertEqual(new, [], (a, b, name, new))

    def test_real_gap_stays_a_removal_and_a_return(self):
        left, mid, right = load_snap("2026-11-11"), load_snap("2026-11-18"), load_snap("2026-11-20")
        _p, removed, added_mid = entity_key.diff_providers(left, mid)
        self.assertTrue(any("ILIRIKA" in x["legalName"] for x in removed))
        self.assertEqual(entity_key.identity_churn(removed, added_mid), [])
        _p, removed_mid, added = entity_key.diff_providers(mid, right)
        self.assertTrue(any("ILIRIKA" in x["legalName"] for x in added))
        self.assertEqual(entity_key.identity_churn(removed_mid, added), [])

    def test_rename_with_same_lei_stays_one_provider(self):
        prev, nxt = load_snap("2026-11-27"), load_snap("2026-12-03")
        _p, removed, added = entity_key.diff_providers(prev, nxt)
        self.assertFalse(any("WEB3" in x["legalName"] or "VAAC" in x["legalName"] for x in removed + added))

    def test_shared_lei_keeps_flowdesk_and_follows_aplo_by_name(self):
        prev, nxt = load_snap("2026-09-08"), load_snap("2026-09-15")
        pairs, removed, added = entity_key.diff_providers(prev, nxt)
        self.assertFalse(any("FLOWDESK" in x["legalName"] for x in removed + added))
        self.assertTrue(any("FLOWDESK" in a["legalName"] and "FLOWDESK" in b["legalName"] for a, b in pairs))
        self.assertFalse(any("APLO" in a["legalName"] and "FLOWDESK" in b["legalName"] for a, b in pairs))
        self.assertFalse(any("FLOWDESK" in a["legalName"] and "APLO" in b["legalName"] for a, b in pairs))
        aplo = [(a, b) for a, b in pairs if "APLO" in a["legalName"]]
        self.assertEqual(len(aplo), 1)
        self.assertIn("APLO", aplo[0][1]["legalName"])
        self.assertEqual(aplo[0][0]["lei"], "984500AB011S3AEF6706")
        self.assertEqual(aplo[0][1]["lei"], "969500YKHZ31GZ7AAU02")
        self.assertEqual(entity_key.identity_churn(removed, added), [])

    def test_prosegur_suffix_is_the_same_provider_since_july(self):
        old = next(x for x in load_snap("2026-07-13") if "PROSEGUR" in x["legalName"])
        current = {"legalName": "PROSEGUR CUSTODIA DE ACTIVOS DIGITALES S.L.U.", "homeState": "ES", "lei": ""}
        self.assertEqual(old["lei"], "59800G0P3PV13KLX615")
        self.assertNotIn("S.L.U.", old["legalName"])
        self.assertTrue(entity_key.same_provider(old, current))
        self.assertEqual(entity_key.name_stem(old["legalName"]), entity_key.name_stem(current["legalName"]))
        first = None
        for stem in ("2026-07-13", "2026-09-08", "2026-10-16"):
            if any(entity_key.same_provider(current, it) for it in load_snap(stem)):
                first = stem
                break
        self.assertEqual(first, "2026-07-13")

    def test_two_valid_leis_are_not_the_same_provider(self):
        a = {"legalName": "Misma Sociedad S.A.", "homeState": "ES", "lei": "529900OSVFQK3XISEQ85"}
        b = {"legalName": "Misma Sociedad S.A.", "homeState": "ES", "lei": "254900GTP4UXQO1UMI36"}
        self.assertFalse(entity_key.same_provider(a, b))

    def test_record_key_still_matches_slugs_json(self):
        slugs = json.loads((ROOT / "data/slugs.json").read_text(encoding="utf-8"))
        ents = json.loads((ROOT / "data/build.json").read_text(encoding="utf-8"))["ents"]
        missing = [(e["slug"], entity_key.record_key(e)) for e in ents if entity_key.record_key(e) not in slugs]
        self.assertEqual(missing, [])

    def test_refresh_and_build_use_the_shared_key(self):
        refresh = (ROOT / "scripts/refresh.py").read_text(encoding="utf-8")
        build = (ROOT / "scripts/build_site.py").read_text(encoding="utf-8")
        self.assertIn("diff_providers", refresh)
        self.assertIn("identity_churn", refresh)
        self.assertNotIn("def keyof", refresh)
        self.assertNotIn("def ekey", refresh)
        self.assertIn("same_provider", build)
        self.assertNotIn("def _keyof", build)
        self.assertNotIn("def _related", build)


if __name__ == "__main__":
    unittest.main()
