r"""Tests of analyse_full_runs.py on synthetic data with known answers. No game data is read.

  python -m pytest -q test_analyse_full_runs.py      or      python test_analyse_full_runs.py"""
import gzip
import itertools
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyse_full_runs as A  # noqa: E402


def brute_p(d):
    """Independent brute force: every sign pattern by itertools, mean compared with the observed mean."""
    d = list(d)
    T = sum(d) / len(d)
    c = sum(1 for s in itertools.product((1, -1), repeat=len(d)) if sum(a * b for a, b in zip(s, d)) / len(d) >= T - 1e-12)
    return c / 2 ** len(d)


class Stats(unittest.TestCase):
    def test_hand_cases(self):
        # (0.3, 0.2, 0.1): only the all plus pattern reaches T = 0.2, so 1/8
        self.assertEqual(A.signflip_p([0.3, 0.2, 0.1])["p"], 1 / 8)
        # (0.3, 0.2, -0.1): T = 0.1333; all plus, and (+,+,+) with the third flipped gives 0.2, so 2/8
        self.assertEqual(A.signflip_p([0.3, 0.2, -0.1])["p"], 2 / 8)
        # (0.2, 0): flipping the zero changes nothing, 2/4
        self.assertEqual(A.signflip_p([0.2, 0.0])["p"], 2 / 4)
        # all zero: every pattern ties, p = 1
        self.assertEqual(A.signflip_p([0.0, 0.0, 0.0])["p"], 1.0)
        # one unit, positive: patterns +0.5 and -0.5, p = 1/2
        self.assertEqual(A.signflip_p([0.5])["p"], 0.5)
        # four positive: smallest p 1/16 = 0.0625 (registration 8.2 item 7)
        self.assertEqual(A.signflip_p([0.1, 0.2, 0.3, 0.4])["p"], 1 / 16)
        self.assertEqual(A.signflip_p([])["p"], 1.0)

    def test_exact_against_brute_force(self):
        rng = np.random.default_rng(7)
        for n in range(1, 11):
            for _ in range(5):
                d = np.round(rng.normal(0.05, 0.2, n), 2)        # rounded, so ties occur
                self.assertAlmostEqual(A.signflip_p(d)["p"], brute_p(d), places=12, msg=str(d))

    def test_ties_with_float_noise(self):
        # 0.1 + 0.2 style rounding: the pattern equal to T in exact arithmetic must count
        d = [0.1, 0.2, 0.3]
        self.assertEqual(A.signflip_p(d)["p"], brute_p(d))
        d = [1 / 3, 1 / 3, -1 / 3, 2 / 3 - 1 / 3]
        self.assertEqual(A.signflip_p(d)["p"], brute_p(d))

    def test_monte_carlo_close_to_exact(self):
        d = np.array([0.2, 0.1, -0.05, 0.15, 0.0, 0.3, -0.1, 0.05, 0.12, 0.08, -0.02, 0.2])
        ex = A.signflip_p(d)["p"]
        mc = A.signflip_p(d, exact_max=0, draws=200_000, seed=[20261217, 1])
        self.assertEqual(mc["method"], "monte carlo")
        se = (ex * (1 - ex) / 200_000) ** 0.5
        self.assertLess(abs(mc["p"] - ex), 5 * se + 1e-5)

    def test_monte_carlo_reproducible_and_formula(self):
        d = [0.3, -0.1, 0.2, 0.05]
        a = A.signflip_p(d, exact_max=0, draws=1000, seed=[20261217, 3])
        b = A.signflip_p(d, exact_max=0, draws=1000, seed=[20261217, 3])
        self.assertEqual(a["p"], b["p"])
        self.assertEqual(a["p"], (1 + a["count"]) / 1001)
        # brute force count with the same draws, one shot, independent code path
        rng = np.random.default_rng([20261217, 3])
        u = rng.random((1000, 4))
        T = np.mean(d)
        c = sum(1 for row in u if np.mean([(1 if x < 0.5 else -1) * y for x, y in zip(row, d)]) >= T - 1e-12)
        self.assertEqual(a["count"], c)

    def test_monte_carlo_chunk_invariance(self):
        d = list(np.linspace(-0.2, 0.4, 25))
        old = A.MC_CHUNK
        try:
            A.MC_CHUNK = 777
            a = A.signflip_p(d, exact_max=20, draws=5000, seed=[20261217, 5])
            A.MC_CHUNK = 5000
            b = A.signflip_p(d, exact_max=20, draws=5000, seed=[20261217, 5])
        finally:
            A.MC_CHUNK = old
        self.assertEqual(a["count"], b["count"])
        self.assertEqual(a["method"], "monte carlo")

    def test_exact_threshold(self):
        self.assertEqual(A.signflip_p(np.ones(20) * 0.1)["method"], "exact")
        self.assertEqual(A.signflip_p(np.ones(20) * 0.1)["p"], 1 / 2 ** 20)
        r = A.signflip_p(np.ones(21) * 0.1, draws=1000, seed=[1, 1])
        self.assertEqual(r["method"], "monte carlo")
        self.assertEqual(r["p"], 1 / 1001)
        with self.assertRaises(A.Refused):
            A.signflip_p(np.ones(21), draws=10, seed=None)

    def test_bootstrap_fixed_seed(self):
        d = [0.1, 0.2, 0.3, -0.1, 0.0]
        a = A.bootstrap_ci(d, [20261218, 1])
        b = A.bootstrap_ci(d, [20261218, 1])
        self.assertEqual((a["lo"], a["hi"]), (b["lo"], b["hi"]))
        rng = np.random.default_rng([20261218, 1])
        idx = rng.integers(0, 5, size=(10000, 5))
        means = np.array(d)[idx].mean(axis=1)
        self.assertAlmostEqual(a["lo"], float(np.percentile(means, 2.5)), places=15)
        self.assertAlmostEqual(a["hi"], float(np.percentile(means, 97.5)), places=15)
        self.assertLessEqual(a["lo"], np.mean(d))
        self.assertGreaterEqual(a["hi"], np.mean(d))
        c = A.bootstrap_ci([0.4], [1, 1])
        self.assertEqual((c["lo"], c["hi"]), (0.4, 0.4))

    def test_holm_known_example(self):
        # classic example: p = 0.01, 0.04, 0.03, 0.005 with m = 4
        h = A.holm({"a": 0.01, "b": 0.04, "c": 0.03, "d": 0.005})
        self.assertTrue(h["d"]["rejected"])    # 0.005 <= 0.0125
        self.assertTrue(h["a"]["rejected"])    # 0.01 <= 0.0167
        self.assertFalse(h["c"]["rejected"])   # 0.03 > 0.025, stop
        self.assertFalse(h["b"]["rejected"])   # after the stop, even though 0.04 <= 0.05
        self.assertAlmostEqual(h["d"]["p_adjusted"], 0.02)
        self.assertAlmostEqual(h["a"]["p_adjusted"], 0.03)
        self.assertAlmostEqual(h["c"]["p_adjusted"], 0.06)
        self.assertAlmostEqual(h["b"]["p_adjusted"], 0.06)
        # ten tests, thresholds 0.005 .. 0.05
        p = {f"T{i}": 0.004 for i in range(1, 11)}
        self.assertTrue(all(v["rejected"] for v in A.holm(p).values()))
        p["T1"] = 0.0051
        h = A.holm(p)
        self.assertTrue(h["T2"]["rejected"])
        self.assertEqual(h["T1"]["rank"], 10)
        self.assertTrue(h["T1"]["rejected"])   # last rank, threshold 0.05

    def test_skew_and_bca(self):
        self.assertAlmostEqual(A.skewness([0.0, 0.0, 3.0]), 2 / 2 ** 1.5)
        self.assertEqual(A.skewness([1.0, 1.0, 1.0]), 0.0)
        self.assertIsNone(A.skewness([1.0, 2.0]))
        d = [0.1, 0.25, -0.05, 0.3, 0.0, 0.12, 0.2, -0.1]
        b = A.bca_ci(d, [20261218, 2])
        self.assertLess(b["lo"], np.mean(d))
        self.assertGreater(b["hi"], np.mean(d))
        # symmetric data: z0 near 0, acceleration exactly 0, BCa close to the percentile interval
        sym = [-0.2, -0.1, 0.0, 0.1, 0.2]
        bs, ps = A.bca_ci(sym, [1, 1]), A.bootstrap_ci(sym, [1, 1])
        self.assertAlmostEqual(bs["acceleration"], 0.0, places=12)
        self.assertLess(abs(bs["lo"] - ps["lo"]), 0.02)
        self.assertIsNone(A.bca_ci([0.0, 0.0, 0.0], [1, 1])["lo"])

    def test_standing_faults_per_arm(self):
        arms = ["coach5l_v3", "handover8_v3"]
        self.assertEqual(A.standing_faults({"pass": True}, arms), {})
        self.assertEqual(set(A.standing_faults(None, arms)), set(arms))
        r = A.standing_faults({"pass": False, "faults": 1, "first": [["handover8_v3|1|0 B1", {"act without pass": 5}]]}, arms)
        self.assertEqual(set(r), {"handover8_v3"})
        r = A.standing_faults({"pass": False, "faults": 1, "first": [["eval-rows.json/viol_total", 3]]}, arms)
        self.assertEqual(set(r), set(arms))
        r = A.standing_faults({"pass": False, "faults": 2, "first": [["handover8_v3|1|0 B1", {}]]}, arms)
        self.assertEqual(set(r), set(arms))                              # a fault beyond the listed ones names no arm
        r = A.standing_faults({"pass": False, "faults_per_arm": {"handover8_v3": 2, "": 0}}, arms)
        self.assertEqual(set(r), {"handover8_v3"})

    def test_standing_faults_runner_45b_format(self):
        """Runner 4.5b (standing_f4.per_arm): faults_per_arm arm -> list with "_no_arm" (copied into every arm), faults_per_arm_count with ""."""
        arms = ["coach5l_v3", "handover8_v3"]
        rec = {"pass": False, "faults": 2, "first": [["handover8_v3|1|0 B1", {}], ["handover8_v3|1|1 B1", {}]],
               "faults_per_arm": {"coach5l_v3": [], "handover8_v3": [["handover8_v3|1|0 B1", {}], ["handover8_v3|1|1 B1", {}]], "_no_arm": []},
               "faults_per_arm_count": {"coach5l_v3": 0, "handover8_v3": 2, "": 0}}
        self.assertEqual(A.standing_faults(rec, arms), {"handover8_v3": "standing faults 2"})
        lists_only = {k: v for k, v in rec.items() if k != "faults_per_arm_count"}
        self.assertEqual(set(A.standing_faults(lists_only, arms)), {"handover8_v3"})
        f = ["eval-rows.json/viol", 1]
        no_arm = {"pass": False, "faults": 1, "first": [f], "faults_per_arm": {"coach5l_v3": [f], "handover8_v3": [f], "_no_arm": [f]},
                  "faults_per_arm_count": {"coach5l_v3": 1, "handover8_v3": 1, "": 1}}
        self.assertEqual(set(A.standing_faults(no_arm, arms)), set(arms))
        no_count = {k: v for k, v in no_arm.items() if k != "faults_per_arm_count"}
        no_count["faults_per_arm"] = {"coach5l_v3": [], "handover8_v3": [], "_no_arm": [f]}     # "_no_arm" alone still counts against every arm
        self.assertEqual(set(A.standing_faults(no_count, arms)), set(arms))

    def test_a12_and_label(self):
        self.assertEqual(A.a12([1, 2], [0, 0]), 1.0)
        self.assertEqual(A.a12([1, 1], [1, 1]), 0.5)
        lab = A.run_label([0.1] * 10)
        self.assertEqual(lab["p_more"], 1 / 1024)
        self.assertEqual(lab["label"], "more")
        self.assertEqual(A.run_label([-0.1] * 10)["label"], "fewer")
        self.assertEqual(A.run_label([0.1, -0.1] * 5)["label"], "no clear difference")


def mk_game(name, family, lists, found, groups=(1, 2), arms=A.ARMS, kept=()):
    """found: arm -> group -> {bug: first step} (episode 0); the other episodes find nothing."""
    eps = {}
    for arm in arms:
        for g in groups:
            for e in range(3):
                eps[(arm, g, e)] = {"found": dict(found.get(arm, {}).get(g, {})) if e == 0 else {}, "passes": None}
    full = {"confirmed": lists.get("confirmed", sorted({b for k in A.KINDS for b in lists.get(k, [])})),
            **{k: lists.get(k, []) for k in A.KINDS}}
    full["other"] = [b for b in full["confirmed"] if not any(b in full[k] for k in A.KINDS)]
    return A.Game(name, family, full, kept, full["confirmed"], list(groups), eps, list(arms))


class Measures(unittest.TestCase):
    def test_share_found_once_per_run(self):
        # bug x found in episodes 0 and 1 of group 1 counts once; share = 1/2 in run 1, 0 in run 2
        G = mk_game("g", "F", {"P": ["x", "y"]}, {})
        G.eps[("coach5l_v3", 1, 0)]["found"] = {"x": 10}
        G.eps[("coach5l_v3", 1, 1)]["found"] = {"x": 900}
        self.assertEqual(G.run_shares("coach5l_v3", G.kind_list("P")), [0.5, 0.0])
        self.assertEqual(G.run_shares("coach5l_v3", G.kind_list("P"), by_step=250), [0.5, 0.0])
        G.eps[("coach5l_v3", 1, 0)]["found"] = {}
        self.assertEqual(G.run_shares("coach5l_v3", G.kind_list("P"), by_step=250), [0.0, 0.0])
        self.assertEqual(G.run_shares("coach5l_v3", G.kind_list("P"), by_step=1000), [0.5, 0.0])

    def test_left_out_games_and_difference(self):
        g1 = mk_game("g1", "F1", {"P": ["a"], "RP": ["r"]}, {"split_v3": {1: {"r": 5}, 2: {"r": 5}}})
        g2 = mk_game("g2", "F2", {"P": ["b"]}, {})                       # no RP bug: left out of RP
        c = A.comparison([g1, g2], "split_v3", "coach5l_v3", "RP", False, [1, 4], [2, 4])
        self.assertEqual(c["n"], 1)
        self.assertEqual(list(c["per_game"]), ["g1"])
        self.assertEqual(c["D"], 1.0)
        self.assertEqual(c["p"], 0.5)

    def test_d_equals_difference_of_scores(self):
        g = mk_game("g", "F", {"R": ["a", "b", "c"]}, {"reflex_v3": {1: {"a": 1, "b": 1}, 2: {"c": 1}}, "coach5l_v3": {2: {"a": 3}}})
        c = A.comparison([g], "reflex_v3", "coach5l_v3", "R", False, [1, 3], [2, 3])
        self.assertAlmostEqual(c["per_game"]["g"]["S_a"], 0.5)
        self.assertAlmostEqual(c["per_game"]["g"]["S_b"], 1 / 6)
        self.assertAlmostEqual(c["D"], 0.5 - 1 / 6)

    def test_shifted_test(self):
        # d = (-0.05, -0.05, -0.05): shifted d + 0.10 all positive, p = 1/8; unshifted D = -0.05
        gs = []
        for i in range(3):
            gs.append(mk_game(f"g{i}", "F", {"P": [f"p{j}" for j in range(20)]},
                              {"coach5l_v3": {1: {f"p{j}": 1 for j in range(20)}, 2: {f"p{j}": 1 for j in range(20)}},
                               "split_v3": {1: {f"p{j}": 1 for j in range(19)}, 2: {f"p{j}": 1 for j in range(19)}}}))
        c = A.comparison(gs, "split_v3", "coach5l_v3", "P", True, [1, 7], [2, 7])
        self.assertAlmostEqual(c["D"], -0.05)
        self.assertEqual(c["p"], 1 / 8)
        u = A.comparison(gs, "split_v3", "coach5l_v3", "P", False, [1, 7], [2, 7])
        self.assertEqual(u["p"], 1.0)
        self.assertEqual(c["not_worse_report"]["units_below_minus_margin"], 0)
        self.assertAlmostEqual(c["not_worse_report"]["worst_d"], -0.05)
        m = A.comparison(gs, "split_v3", "coach5l_v3", "P", 0.05, [1, 7], [2, 7])
        self.assertEqual(m["p"], 1.0)                                    # d + 0.05 = 0 in every game: every pattern ties
        self.assertEqual(m["margin"], 0.05)

    def test_family_unit_and_kept_variant(self):
        g1 = mk_game("g1", "Q", {"RP": ["a", "k"]}, {"split_v3": {1: {"a": 1}, 2: {"a": 1}}}, kept=["k"])
        g2 = mk_game("g2", "Q", {"RP": ["b"]}, {"split_v3": {1: {"b": 1}, 2: {}}}, kept=["b"])
        g3 = mk_game("g3", "C", {"RP": ["c"]}, {}, kept=["c"])
        c = A.comparison([g1, g2, g3], "split_v3", "coach5l_v3", "RP", False, [1, 4], [2, 4], unit="family")
        self.assertEqual(c["units"], {"C": 0.0, "Q": (0.5 + 0.5) / 2})
        k = A.comparison([g1, g2, g3], "split_v3", "coach5l_v3", "RP", False, [1, 4], [2, 4], variant="kept")
        self.assertEqual(k["per_game"]["g1"]["d"], 0.0)          # only k is kept in g1, never found
        self.assertEqual(k["per_game"]["g2"]["d"], 0.5)


class Descriptive(unittest.TestCase):
    def test_pooled_lone_pair_by_hand(self):
        # groups 1..4 -> pairs (1, 2) and (3, 4); RP bugs a, b
        found = {"split_v3": {1: {"a": 1}, 2: {"b": 1}, 3: {}, 4: {}},
                 "coach5l_v3": {1: {"a": 1}, 3: {"a": 1}},
                 "reflex_v3": {2: {"b": 1}}}
        G = mk_game("g", "F", {"RP": ["a", "b"]}, found, groups=(1, 2, 3, 4))
        r = A.pooled_lone_pair([G])["per_game"]["g"]["RP"]
        # pair 1: mix {a, b} = 1.0; coach(1) + reflex(2) = {a, b} = 1.0; coach(2) + reflex(1) = {} = 0; pooled 0.5
        # pair 2: mix {} = 0; coach(3) + reflex(4) = {a} = 0.5; coach(4) + reflex(3) = {} = 0; pooled 0.25
        self.assertAlmostEqual(r["mix"], 0.5)
        self.assertAlmostEqual(r["pooled"], 0.375)
        self.assertAlmostEqual(r["d"], 0.125)
        self.assertEqual(r["pairs"], 2)
        odd = mk_game("h", "F", {"RP": ["a"]}, {}, groups=(1, 2, 3))
        self.assertIn("note", A.pooled_lone_pair([odd])["per_game"]["h"])

    def test_kind_rule_on_full_by_hand(self):
        # two groups x 3 episodes = 6 episodes per body; gate passes set by hand
        G = mk_game("g", "F", {"P": ["p"], "R": ["r"], "RP": ["c"]}, {}, groups=(1, 2))
        def setpass(arm, bug, n):
            k = 0
            for g in (1, 2):
                for e in range(3):
                    x = G.eps[(arm, g, e)]
                    x["passes"] = set(x["passes"] or ())
                    if k < n:
                        x["passes"].add(bug)
                    k += 1
        for arm in A.ARMS:
            for g in (1, 2):
                for e in range(3):
                    G.eps[(arm, g, e)]["passes"] = set()
        setpass("coach5l_v3", "p", 3)        # 0.50: P met
        setpass("reflex_v3", "p", 1)         # 0.167 < 0.25
        setpass("reflex_v3", "r", 3)         # 0.50
        setpass("coach7_v3", "r", 2)         # 0.333: R not met (coach7 must be below 0.25)
        setpass("random", "c", 1)            # 0.167: RP met
        out = A.kind_rule_on_full([G])
        self.assertTrue(out["per_bug"]["g"]["p"]["still_meets"])
        self.assertFalse(out["per_bug"]["g"]["r"]["still_meets"])
        self.assertTrue(out["per_bug"]["g"]["c"]["still_meets"])
        self.assertEqual(out["per_bug"]["g"]["p"]["shares"]["coach5l_v3"], 0.5)
        self.assertEqual(out["still_meet"]["R"], {"bugs": 1, "still_meet": 0})


class Answers(unittest.TestCase):
    def fam(self, shown=(), contradicted=(), t10_hi=0.5):
        r = {}
        for t in A.TESTS:
            r[t[0]] = {"shown": t[0] in shown, "contradicted": t[0] in contradicted, "ci95": {"lo": 0, "hi": t10_hi if t[0] == "T10" else 0.5}}
        return r

    def test_rq1(self):
        ok = {"status": "pass"}
        self.assertEqual(A.answers(self.fam(shown=["T1"]), ok)["RQ1"]["answer"], "yes")
        self.assertEqual(A.answers(self.fam(shown=["T1"]), {"status": "fail", "failing": ["x"]})["RQ1"]["answer"], "no")
        self.assertEqual(A.answers(self.fam(contradicted=["T1"]), ok)["RQ1"]["answer"], "no")
        self.assertEqual(A.answers(self.fam(), ok)["RQ1"]["answer"], "inconclusive")
        self.assertEqual(A.answers(self.fam(shown=["T1"]), {"status": "missing", "missing": ["g"]})["RQ1"]["answer"], "inconclusive")

    def test_rq2(self):
        ok = {"status": "pass"}
        self.assertEqual(A.answers(self.fam(shown=["T2", "T3"]), ok)["RQ2"]["answer"], "yes")
        self.assertEqual(A.answers(self.fam(contradicted=["T2", "T3"]), ok)["RQ2"]["answer"], "no")
        a = A.answers(self.fam(shown=["T3"]), ok)["RQ2"]
        self.assertEqual(a["answer"], "inconclusive, in one direction only")
        self.assertEqual(a["shown"], ["T3"])
        self.assertEqual(A.answers(self.fam(contradicted=["T2"]), ok)["RQ2"]["answer"], "inconclusive")

    def test_rq3(self):
        ok = {"status": "pass"}
        six = ["T4", "T5", "T6", "T7", "T8", "T9"]
        self.assertEqual(A.answers(self.fam(shown=six), ok)["RQ3"]["answer"], "yes")
        self.assertEqual(A.answers(self.fam(shown=six[:5], contradicted=["T9"]), ok)["RQ3"]["answer"], "no")
        a = A.answers(self.fam(shown=six[:4]), ok)["RQ3"]
        self.assertEqual(a["answer"], "inconclusive")
        self.assertEqual(a["not_shown"], ["T8", "T9"])

    def test_rq4(self):
        ok = {"status": "pass"}
        self.assertEqual(A.answers(self.fam(shown=["T10"]), ok)["RQ4"]["answer"], "yes")
        self.assertEqual(A.answers(self.fam(t10_hi=0.09), ok)["RQ4"]["answer"], "no")
        self.assertEqual(A.answers(self.fam(t10_hi=0.10), ok)["RQ4"]["answer"], "inconclusive")

    def test_decide_noninferiority_needs_both(self):
        def r(p, lo, hi, shift):
            return {"p": p, "n": 10, "unit": "game", "shifted": shift, "ci95": {"lo": lo, "hi": hi}}
        res = {"T7": r(0.001, -0.12, 0.0, True), "T9": r(0.001, -0.08, 0.0, True), "T8": r(0.001, 0.01, 0.2, False), "T4": r(0.9, -0.3, -0.01, False)}
        A.decide(res, A.holm({k: v["p"] for k, v in res.items()}))
        self.assertTrue(res["T7"]["rejected"])
        self.assertFalse(res["T7"]["shown"])                    # interval reaches below -0.10
        self.assertTrue(res["T9"]["shown"])
        self.assertTrue(res["T8"]["shown"])
        self.assertTrue(res["T4"]["contradicted"])
        res2 = {"T7": r(0.9, -0.3, -0.11, True)}
        A.decide(res2, A.holm({"T7": 0.9}))
        self.assertTrue(res2["T7"]["contradicted"])


class Guards(unittest.TestCase):
    def test_path_guard(self):
        B = 475700
        with self.assertRaises(A.Refused):
            A.guard_path(rf"D:\x\g{B + 60075}\armed", B, "development")
        with self.assertRaises(A.Refused):
            A.guard_path(rf"D:\x\s{10 * (B + 60085) + 2}", B, "final")          # an episode seed of a closed group
        with self.assertRaises(A.Refused):
            A.guard_path(r"D:\fps-slr\runner\full\openfire\armed", B, "development")
        A.guard_path(rf"D:\x\g{B + 90006}\armed", B, "development")
        A.guard_path(rf"D:\x\full\g{B + 60075}", B, "final")                   # registered group, final mode

    def test_unit_guard(self):
        B = 475700
        u = {"game": "openfire", "groups": [B + 60070], "launch": 10 * (B + 60070) + 9, "k": 3, "steps": 1000, "registration": None}
        with self.assertRaises(A.Refused):
            A.guard_unit(u, "openfire", B, "development", "armed")
        u2 = dict(u, groups=list(range(B + 60070, B + 60080)))
        self.assertEqual(len(A.guard_unit(u2, "openfire", B, "final", "armed")), 10)
        with self.assertRaises(A.Refused):
            A.guard_unit(dict(u2, groups=list(range(B + 60071, B + 60081))), "openfire", B, "final", "armed")
        with self.assertRaises(A.Refused):
            A.guard_unit(dict(u2, launch=10 * (B + 60071) + 9), "openfire", B, "final", "armed")
        self.assertEqual(len(A.guard_unit(dict(u, groups=list(range(B + 60070, B + 60073))), "openfire", B, "final", "clean")), 3)
        A.guard_unit(dict(u, groups=[B + 90006], launch=10 * (B + 90006) + 9), "openfire", B, "development", "armed")

    def test_list_checks(self):
        armed = ["a", "b", "c", "d"]
        ok = A.check_list("g", {"game": "g", "confirmed": ["a", "b", "c"], "P": ["a"], "R": ["b"], "RP": []}, armed)
        self.assertEqual(ok["other"], ["c"])
        for bad in ({"game": "g", "confirmed": ["a"], "P": ["a"], "R": ["a"], "RP": []},
                    {"game": "g", "confirmed": ["a"], "P": ["b"], "R": [], "RP": []},
                    {"game": "g", "confirmed": ["a", "z"], "P": [], "R": [], "RP": []},
                    {"game": "h", "confirmed": [], "P": [], "R": [], "RP": []}):
            with self.assertRaises(A.Refused):
                A.check_list("g", bad, armed)

    def test_coverage(self):
        armed = ["a", "b"]
        self.assertTrue(A.covered({"armed": 2, "disc": {}}, armed))
        self.assertFalse(A.covered({"armed_n": 3, "disc": {}}, armed))
        self.assertTrue(A.covered({"disc": {"a": [], "b": [3], "z": []}}, armed))
        self.assertFalse(A.covered({"disc": {"a": []}}, armed))


class EndToEnd(unittest.TestCase):
    """A synthetic final mode experiment written to disk in the runner's format, through make-manifest and analyse."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def build(self, games=("openfire", "inexor", "cube")):
        rng = np.random.default_rng(11)
        reg = {"games": {}}
        plan = {"mode": "final", "label": "synthetic", "registry": str(self.tmp / "REG.json"), "clean_mode": "disarmed", "fairness": False,
                "decision_time": [{"path": str(self.tmp / "t.csv"), "sweep": "s"}], "games": {}}
        lines = ["sweep,game,agent,median,p95,p99,max,over_133,over_16_7,n"]
        for g in games:
            base = A.GAMES[g][2]
            armed = [f"{g}-{k}{i}" for k in ("P", "R", "RP") for i in range(3)] + [f"{g}-X0"]
            row = {"base": base, "armed": armed, "kept": {"P": armed[0:3], "R": armed[3:6], "RP": armed[6:9]}, "eval_output": "eval-rows-refill.json",
                   "coach7": {"carry": True}}
            reg["games"][g] = row
            # main list (D281o): the kept kinds, 3 per kind; strict list: a smaller every block subset, 1 per kind
            lst = {"game": g, "confirmed": armed[:9], "P": armed[0:3], "R": armed[3:6], "RP": armed[6:9]}
            strict = {"game": g, "confirmed": armed[:9], "P": armed[0:1], "R": armed[3:4], "RP": armed[6:7]}
            (self.tmp / "lists").mkdir(exist_ok=True)
            (self.tmp / "lists-strict").mkdir(exist_ok=True)
            (self.tmp / "lists" / f"{g}.json").write_text(json.dumps(lst))
            (self.tmp / "lists-strict" / f"{g}.json").write_text(json.dumps(strict))
            lines.append(f"s,{g},coach5l_v3,0.1,0.4,1.0,50,0,1,1000")
            ent = {"list": str(self.tmp / "lists" / f"{g}.json"), "strict_list": str(self.tmp / "lists-strict" / f"{g}.json")}
            for leg, n, mode in (("armed", 10, "armed"), ("clean", 3, "disarmed")):
                root = self.tmp / "full" / g / leg
                groups = list(range(base + 60070, base + 60070 + n))
                rows = {}
                for arm in A.ARMS:
                    (root / arm).mkdir(parents=True)
                    eps = []
                    for gr in groups:
                        for e in range(3):
                            disc = {}
                            if mode == "armed":
                                for b in armed[:9]:
                                    pr = 0.6 if (arm.startswith("coach") and "-P" in b and "RP" not in b) or (arm == "reflex_v3" and "-R" in b and "RP" not in b) \
                                        or (arm.startswith("split") and "RP" in b) else 0.1
                                    disc[b] = [int(rng.integers(1, 1001))] if rng.random() < pr else []
                            rows[f"{arm}|{gr}|{e}"] = {"armed": len(armed), "disc": {k: v for k, v in disc.items() if v}, "errors": [], "steps": 1000}
                            eps.append({"group": gr, "episode": e, "steps": 1000, "wall_s": 7.0})
                    (root / arm / "episodes.jsonl").write_text("\n".join(json.dumps(x) for x in eps))
                    (root / arm / "runner_f4.json").write_text(json.dumps({"at": "2026-12-17 20:00:00", "ended": "2026-12-17 20:05:00", "rc": 0}))
                (root / "eval-rows-refill.json").write_text(json.dumps(rows))
                unit = {"game": g, "mode": mode, "arms": list(A.ARMS), "groups": groups, "k": 3, "steps": 1000, "launch": 10 * (base + 60070) + 9, "registration": "x"}
                (root / "unit-f4.json").write_text(json.dumps({"unit": unit, "row_sha256": A.canon(row)}))
                (root / "DONE").write_text("x")
                (root / "kept-f4.json").write_text(json.dumps({"complete": True, "episodes_with_evaluator_errors": []}))
                if leg == "armed":
                    (root / "standing-f4.json").write_text(json.dumps({"pass": True, "listed": []}))
                ent[f"{leg}_root"] = str(root)
            plan["games"][g] = ent
        (self.tmp / "REG.json").write_text(json.dumps(reg))
        (self.tmp / "t.csv").write_text("\n".join(lines))
        (self.tmp / "plan.json").write_text(json.dumps(plan))
        return plan

    def test_end_to_end_and_hash_refusal(self):
        self.build()
        k = self.tmp / "full" / "openfire" / "armed" / "kept-f4.json"                 # disclosure 19: retries copied from the runner record
        k.write_text(json.dumps({"complete": True, "episodes_with_evaluator_errors": [], "per_arm": {"split_v3": {"episode_retry_count": 2}}}))
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        self.assertEqual(res["analysed_games"], ["openfire", "inexor", "cube"])
        self.assertEqual(res["main"]["T1"]["n"], 3)
        self.assertEqual(res["main"]["T1"]["test"]["method"], "exact")
        self.assertEqual(res["main"]["T1"]["test"]["patterns"], 8)
        self.assertEqual(res["time_part"]["status"], "pass")
        self.assertIn("RQ3", res["answers"])
        self.assertTrue((self.tmp / "out" / "TABLES.md").is_file())
        self.assertEqual(set(res["repeat_engine_family"]["T1"]["units"]), {"Godot", "Cube"})
        self.assertEqual(res["per_arm_records"]["openfire"]["armed"]["split_v3"]["episode_retry_count_runner_record"], 2)
        self.assertIsNone(res["per_arm_records"]["inexor"]["armed"]["split_v3"]["episode_retry_count_runner_record"])
        # change one input after the manifest: refused
        p = self.tmp / "full" / "inexor" / "armed" / "eval-rows-refill.json"
        p.write_text(p.read_text().replace('"steps": 1000', '"steps": 1000 ', 1))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out2"), draws=2000)

    def test_main_uses_kept_kinds_and_repeat_uses_strict(self):
        plan = self.build()
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        self.assertEqual((res["primary_reading"], res["second_reading"]), ("kept", "strict"))
        for tid, K in (("T2", "P"), ("T3", "R"), ("T4", "RP")):
            self.assertEqual({v["n_bugs"] for v in res["main"][tid]["per_game"].values()}, {3})
            self.assertEqual({v["n_bugs"] for v in res["repeat_second_reading"][tid]["per_game"].values()}, {1})
        # T1 uses all confirmed bugs, and is not repeated in repeat two (9.2, review 2 P1-2)
        self.assertEqual({v["n_bugs"] for v in res["main"]["T1"]["per_game"].values()}, {9})
        self.assertEqual(list(res["repeat_second_reading"]), [t[0] for t in A.TESTS[1:]])
        self.assertEqual(res["kept_bugs_meeting_the_same_strict_kind"]["total"]["P"], {"kept_bugs": 9, "same_kind_by_strict_reading": 3})
        # swap by the plan key (variant B): the readings swap, T1 stays
        plan["primary_reading"] = "strict"
        (self.tmp / "plan.json").write_text(json.dumps(plan))
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        sw = A.analyse(str(man), str(self.tmp / "out2"), draws=2000)
        self.assertEqual((sw["primary_reading"], sw["second_reading"]), ("strict", "kept"))
        for tid in ("T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10"):
            self.assertEqual(sw["main"][tid]["units"], res["repeat_second_reading"][tid]["units"])
            self.assertEqual(sw["repeat_second_reading"][tid]["units"], res["main"][tid]["units"])
        self.assertEqual(sw["main"]["T1"]["units"], res["main"]["T1"]["units"])
        self.assertEqual(sw["kept_bugs_meeting_the_same_strict_kind"], res["kept_bugs_meeting_the_same_strict_kind"])
        self.assertIn("Primary reading: strict", (self.tmp / "out2" / "TABLES.md").read_text())
        plan["primary_reading"] = "both"
        (self.tmp / "plan.json").write_text(json.dumps(plan))
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out3"), draws=2000)

    def test_second_repeat_is_nine_tests_with_own_holm_and_test_seeds(self):
        self.build()
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        rep = res["repeat_second_reading"]
        self.assertEqual(len(rep), 9)
        self.assertNotIn("T1", rep)
        self.assertEqual(rep["T2"]["ci95"]["seed"], [A.SEED_KEPT_BOOT, 2])       # seeds [s, i] for test Ti, not the position in the family
        self.assertEqual(rep["T10"]["ci95"]["seed"], [A.SEED_KEPT_BOOT, 10])
        self.assertEqual(res["main"]["T2"]["ci95"]["seed"], [A.SEED_BOOT, 2])
        pv = {t: r["p"] for t, r in rep.items()}
        h = A.holm(pv)
        for t in rep:
            self.assertEqual(rep[t]["holm"], h[t])
        smallest = min(pv, key=pv.get)
        self.assertAlmostEqual(rep[smallest]["holm"]["p_adjusted"], min(1.0, 9 * pv[smallest]))
        self.assertNotIn("second reading", json.dumps(res["repeat_disagreements"].get("T1", [])))

    def test_kept_list_must_equal_registry_kept_kinds_under_both_readings(self):
        plan = self.build(games=("openfire", "inexor"))
        reg = json.loads((self.tmp / "REG.json").read_text())
        reg["games"]["inexor"]["kept"]["P"] = reg["games"]["inexor"]["kept"]["P"][:2]      # the row keeps P0, P1; lists/ says P0, P1, P2
        (self.tmp / "REG.json").write_text(json.dumps(reg))
        for leg in ("armed", "clean"):                                                         # units name the row they were played under
            u = self.tmp / "full" / "inexor" / leg / "unit-f4.json"
            rec = json.loads(u.read_text())
            rec["row_sha256"] = A.canon(reg["games"]["inexor"])
            u.write_text(json.dumps(rec))
        man = self.tmp / "man.json"
        for primary in ("kept", "strict"):                                                     # registration 43dc2ba: both settings refuse
            plan["primary_reading"] = primary
            (self.tmp / "plan.json").write_text(json.dumps(plan))
            A.make_manifest(str(self.tmp / "plan.json"), str(man))
            with self.assertRaises(A.Refused):
                A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        # the strict list is never compared with the registry kept kinds
        reg["games"]["inexor"]["kept"]["P"] = [f"inexor-P{i}" for i in range(3)]
        (self.tmp / "REG.json").write_text(json.dumps(reg))
        for leg in ("armed", "clean"):
            u = self.tmp / "full" / "inexor" / leg / "unit-f4.json"
            rec = json.loads(u.read_text())
            rec["row_sha256"] = A.canon(reg["games"]["inexor"])
            u.write_text(json.dumps(rec))
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        self.assertIn("inexor", res["analysed_games"])

    def test_list_paths_swapped_refused(self):
        plan = self.build(games=("openfire",))
        for ent in plan["games"].values():
            ent["list"], ent["strict_list"] = ent["strict_list"], ent["list"]
        for primary in ("kept", "strict"):
            plan["primary_reading"] = primary
            (self.tmp / "plan.json").write_text(json.dumps(plan))
            man = self.tmp / "man.json"
            A.make_manifest(str(self.tmp / "plan.json"), str(man))
            with self.assertRaises(A.Refused):
                A.analyse(str(man), str(self.tmp / "out"), draws=2000)

    def test_descriptive_arm_dropped_by_runner_keeps_game(self):
        """Runner 4.5b: a descriptive arm whose driver returned non zero is moved out of the unit, the batch is run again on the other arms
        and writes DONE (run_f4.py at c3e51d3, the Drop branch); the evaluator has no rows for that arm. The game stays."""
        self.build(games=("openfire", "inexor"))
        root = self.tmp / "full" / "inexor" / "armed"
        shutil.move(str(root / "handover8_v3"), str(self.tmp / "inexor-armed.dropped-handover8_v3"))
        p = root / "eval-rows-refill.json"
        rows = {k: v for k, v in json.loads(p.read_text()).items() if not k.startswith("handover8_v3|")}
        p.write_text(json.dumps(rows))
        (root / "descriptive-removed-f4.json").write_text(json.dumps([{"arm": "handover8_v3", "why": "driver rc 2"}]))
        self.assertTrue((root / "DONE").is_file())
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        self.assertEqual(res["analysed_games"], ["openfire", "inexor"])
        self.assertFalse(res["per_arm_records"]["inexor"]["armed"]["handover8_v3"]["complete"])
        self.assertNotIn("handover8_v3", res["descriptive"]["2_union_over_runs"]["inexor"])
        self.assertIn("handover8_v3", res["descriptive"]["2_union_over_runs"]["openfire"])
        # without DONE (a refusal or a confirmatory failure, where the runner writes none) the game leaves, as before
        (root / "DONE").unlink()
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out"), draws=2000)

    def test_unit_never_played_is_missing_not_a_crash(self):
        self.build(games=("openfire", "inexor"))
        shutil.rmtree(self.tmp / "full" / "inexor")
        man = self.tmp / "man.json"
        m = A.make_manifest(str(self.tmp / "plan.json"), str(man))
        self.assertIsNone(m["games"]["inexor"]["armed_root"])
        self.assertIn("unit-f4.json", m["games"]["inexor"]["armed_missing"])
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        res = A.analyse(str(man), str(self.tmp / "out"), apply_leave_rule=True, draws=2000)
        self.assertIn("inexor", res["games_left"])

    def test_items_16_and_17(self):
        plan = self.build(games=("sandstorm_cla_go", "inexor"))
        sub = {"games": {g: {"kinds": {"RP": {"subset": [], "rp_whole_gate_only": [f"{g}-RP0", f"{g}-RP1", f"{g}-X0", f"{g}-ZZ"]}}}
                         for g in ("sandstorm_cla_go", "inexor")}}
        (self.tmp / "SUBSET.json").write_text(json.dumps(sub))
        plan["whole_gate"] = str(self.tmp / "SUBSET.json")
        (self.tmp / "plan.json").write_text(json.dumps(plan))
        root = self.tmp / "full" / "sandstorm_cla_go" / "armed"
        ev = json.loads((root / "eval-rows-refill.json").read_text())
        base = A.GAMES["sandstorm_cla_go"][2]
        ev[f"split_v3|{base + 60071}|1"]["steps"] = 600
        (root / "eval-rows-refill.json").write_text(json.dumps(ev))
        ep = [json.loads(x) for x in (root / "split_v3" / "episodes.jsonl").read_text().splitlines()]
        for x in ep:
            if x["group"] == base + 60071 and x["episode"] == 1:
                x.update(steps=600, done_reason="victory")
        (root / "split_v3" / "episodes.jsonl").write_text("\n".join(json.dumps(x) for x in ep))
        man = self.tmp / "man.json"
        m = A.make_manifest(str(self.tmp / "plan.json"), str(man))
        self.assertIn(str((self.tmp / "SUBSET.json").resolve()), m["files"])
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        w = res["descriptive"]["9_4_16_combined_by_whole_gate_alone"]
        self.assertEqual(w["bugs_on_all_33_games"], 8)
        self.assertEqual(w["per_game"]["inexor"]["bugs"], 3)
        self.assertEqual(w["per_game"]["inexor"]["not_on_armed_list"], 1)
        self.assertEqual(w["per_game"]["inexor"]["not_confirmed"], 1)
        self.assertIn("split_v3", w["per_game"]["inexor"]["shares"])
        s17 = res["descriptive"]["9_4_17_sandstorm_cla_go_steps_per_episode"]
        self.assertEqual(s17["split_v3"]["episodes"], 30)
        self.assertEqual(s17["split_v3"]["below_1000"], 1)
        self.assertAlmostEqual(s17["split_v3"]["mean_steps"], (29 * 1000 + 600) / 30)
        self.assertEqual(s17["coach5l_v3"]["mean_steps"], 1000.0)
        self.assertIn("9.4 item 17", (self.tmp / "out" / "TABLES.md").read_text())

    def test_write_plan(self):
        """write-plan on a synthetic runner tree: 33 games, hashes checked against the index, roots named and never opened."""
        tree = self.tmp / "tree"
        (tree / "lists").mkdir(parents=True)
        (tree / "lists-strict").mkdir()
        reg, idx, sub = {"games": {}}, {"games": {}}, {"games": {}}
        for g, (_, _, base) in A.GAMES.items():
            armed = [f"{g}-{k}{i}" for k in ("P", "R", "RP") for i in range(2)] + [f"{g}-X0"]
            kept = {"P": armed[0:2], "R": armed[2:4], "RP": armed[4:6]}
            reg["games"][g] = {"base": base, "armed": armed, "kept": kept}
            sub["games"][g] = {"kinds": {"RP": {"subset": [], "rp_whole_gate_only": armed[4:6]}}}
            (tree / "lists" / f"{g}.json").write_text(json.dumps({"game": g, "confirmed": armed, **kept}))
            (tree / "lists-strict" / f"{g}.json").write_text(json.dumps({"game": g, "confirmed": armed, "P": armed[0:1], "R": [], "RP": []}))
            idx["games"][g] = {"file": f"{g}.json", "sha256": A.sha256_file(tree / "lists" / f"{g}.json"),
                               "strict": {"file": f"../lists-strict/{g}.json", "sha256": A.sha256_file(tree / "lists-strict" / f"{g}.json")}}
        (tree / "REGISTRY-F4.json").write_text(json.dumps(reg))
        (tree / "REGISTRY-F4.pins.json").write_text("{}")
        (tree / "SUBSET.json").write_text(json.dumps(sub))
        idx.update(registry_sha256=A.sha256_file(tree / "REGISTRY-F4.json"), subset=str(tree / "SUBSET.json"),
                   subset_sha256=A.sha256_file(tree / "SUBSET.json"))
        (tree / "lists" / "LISTS-INDEX.json").write_text(json.dumps(idx))
        t = self.tmp / "t.csv"
        t.write_text("sweep,game,agent,p99\n" + "\n".join(f"s,{g},coach5l_v3,1.0" for g in list(A.GAMES)[:30]))
        out = self.tmp / "plan.json"
        full = self.tmp / "full-not-made"
        kw = dict(full_out=str(full), timing=((str(t), "s"),), check_git=False)
        plan = A.write_plan(str(tree), str(out), **kw)
        self.assertFalse(full.exists())
        self.assertEqual(len(plan["games"]), 33)
        self.assertEqual(plan["primary_reading"], "kept")
        self.assertEqual(plan["clean_mode"], "disarmed")
        self.assertTrue(plan["games"]["openfire"]["clean_root"].endswith(str(Path("openfire") / "disarmed")))
        self.assertEqual(len(plan["pins"]), 33 * 2 + 1 + 4)
        self.assertTrue(any("RQ1 would read inconclusive" in n for n in plan["notes"]))
        h = A.sha256_file(out)
        A.write_plan(str(tree), str(out), **kw)
        self.assertEqual(A.sha256_file(out), h)                                                 # deterministic
        self.assertNotIn(b"\r\n", out.read_bytes())
        # the plan feeds make-manifest: every final unit is missing, so the leave rule would apply to all
        m = A.make_manifest(str(out), str(self.tmp / "man.json"))
        self.assertTrue(all(v["armed_root"] is None for v in m["games"].values()))
        self.assertEqual(A.write_plan(str(tree), str(out), "strict", **kw)["primary_reading"], "strict")
        # a list that no longer matches the index refuses; a kept kind that differs from the registry refuses under both readings
        (tree / "lists" / "cube.json").write_text(json.dumps({"game": "cube", "confirmed": reg["games"]["cube"]["armed"], "P": [], "R": [], "RP": []}))
        with self.assertRaises(A.Refused):
            A.write_plan(str(tree), str(out), **kw)
        idx["games"]["cube"]["sha256"] = A.sha256_file(tree / "lists" / "cube.json")
        (tree / "lists" / "LISTS-INDEX.json").write_text(json.dumps(idx))
        for primary in ("kept", "strict"):
            with self.assertRaises(A.Refused):
                A.write_plan(str(tree), str(out), primary, **kw)

    def test_strict_list_must_share_confirmed(self):
        plan = self.build(games=("openfire",))
        p = Path(plan["games"]["openfire"]["strict_list"])
        x = json.loads(p.read_text())
        x["confirmed"] = x["confirmed"][:-1]
        p.write_text(json.dumps(x))
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out"), draws=2000)

    def test_incomplete_game_refused_or_left(self):
        self.build()
        p = self.tmp / "full" / "cube" / "armed" / "eval-rows-refill.json"
        rows = json.loads(p.read_text())
        rows.pop(next(k for k in rows if k.startswith("split_v3|")))
        p.write_text(json.dumps(rows))
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        res = A.analyse(str(man), str(self.tmp / "out"), apply_leave_rule=True, draws=2000)
        self.assertEqual(res["analysed_games"], ["openfire", "inexor"])
        self.assertIn("cube", res["games_left"])

    def test_clean_leg_and_second_reading(self):
        self.build(games=("openfire", "inexor"))
        c = self.tmp / "full" / "inexor" / "clean" / "eval-rows-refill.json"
        rows = json.loads(c.read_text())
        k = next(x for x in rows if x.startswith("random|"))
        rows[k]["disc"] = {"inexor-P0": [12]}
        c.write_text(json.dumps(rows))
        s = self.tmp / "full" / "openfire" / "armed" / "standing-f4.json"
        base = A.GAMES["openfire"][2]
        s.write_text(json.dumps({"pass": True, "listed": [{"episode": f"coach5l_v3|{base + 60070}|0", "arm": "coach5l_v3", "bug": "openfire-RP2",
                                                            "server_acted": True}]}))
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        d = res["descriptive"]
        self.assertEqual(d["7_clean_leg"]["bugs_taken_out"], {"inexor": ["inexor-P0"]})
        self.assertEqual(d["7_clean_leg"]["per_game"]["inexor"]["nonzero"], {"random": {"inexor-P0": 1}})
        self.assertIn("T2", d["7_clean_leg"]["main_without_those_bugs"])
        self.assertEqual(d["15_second_reading"]["games_with_listed_adds"], ["openfire"])

    def test_many_games_use_registered_seed(self):
        gs = [mk_game(f"g{i}", f"F{i % 7}", {"RP": ["a"]}, {"split_v3": {1: {"a": 1}}}) for i in range(21)]
        c = A.comparison(gs, "split_v3", "coach5l_v3", "RP", False, [A.SEED_PERM, 4], [A.SEED_BOOT, 4], draws=3000)
        self.assertEqual(c["test"]["method"], "monte carlo")
        self.assertEqual(c["test"]["seed"], [20261217, 4])
        self.assertEqual(c["p"], 1 / 3001)
        f = A.comparison(gs, "split_v3", "coach5l_v3", "RP", False, None, [A.SEED_FAM_BOOT, 4], unit="family", exact_max=10 ** 6)
        self.assertEqual(f["n"], 7)
        self.assertEqual(f["p"], 1 / 128)

    def test_descriptive_arm_error_keeps_game(self):
        self.build(games=("openfire", "inexor"))
        p = self.tmp / "full" / "inexor" / "armed" / "eval-rows-refill.json"
        rows = json.loads(p.read_text())
        rows[next(k for k in rows if k.startswith("handover8_v3|"))]["errors"] = ["boom"]
        p.write_text(json.dumps(rows))
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        self.assertEqual(res["analysed_games"], ["openfire", "inexor"])
        self.assertNotIn("handover8_v3", res["descriptive"]["2_union_over_runs"]["inexor"])
        rows[next(k for k in rows if k.startswith("reflex_v3|"))]["errors"] = ["boom"]
        p.write_text(json.dumps(rows))
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out"), draws=2000)

    def test_standing_fault_by_arm(self):
        self.build(games=("openfire", "inexor"))
        s = self.tmp / "full" / "inexor" / "armed" / "standing-f4.json"
        base = A.GAMES["inexor"][2]
        s.write_text(json.dumps({"pass": False, "faults": 1, "first": [[f"handover8_v3|{base + 60071}|2 inexor-P0", {"act without pass": 7}]], "listed": []}))
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        self.assertIn("inexor", res["analysed_games"])
        self.assertFalse(res["per_arm_records"]["inexor"]["armed"]["handover8_v3"]["complete"])
        self.assertTrue(res["per_arm_records"]["inexor"]["armed"]["split_v3"]["complete"])
        self.assertIn("16_2_margins_0.05_and_0.15", res["descriptive"])
        s.write_text(json.dumps({"pass": False, "faults": 1, "first": [["eval-rows-refill.json/viol", 1]], "listed": []}))
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out"), draws=2000)

    def test_game_end_episode_is_complete(self):
        self.assertTrue(A.episode_complete(None, 1000, None))
        self.assertTrue(A.episode_complete(None, 637, "defeat"))
        self.assertTrue(A.episode_complete(649, 649, "victory"))
        self.assertFalse(A.episode_complete(None, 637, None))           # early end without a game end: technical fault
        self.assertFalse(A.episode_complete(None, 637, "crash"))
        self.assertFalse(A.episode_complete(637, 640, "victory"))       # step counts disagree
        self.assertFalse(A.episode_complete(None, None, "victory"))
        # in a full synthetic run: a confirmatory arm episode ending on victory at 637 steps keeps the game (sandstorm_cla_go case)
        self.build(games=("sandstorm_cla_go", "inexor"))
        root = self.tmp / "full" / "sandstorm_cla_go" / "armed"
        ev = json.loads((root / "eval-rows-refill.json").read_text())
        base = A.GAMES["sandstorm_cla_go"][2]
        for arm, why in (("split_v3", "victory"), ("coach5l_v3", "defeat")):
            ev[f"{arm}|{base + 60071}|1"].pop("steps")
            ep = [json.loads(x) for x in (root / arm / "episodes.jsonl").read_text().splitlines()]
            for x in ep:
                if x["group"] == base + 60071 and x["episode"] == 1:
                    x.update(steps=637, done_reason=why)
            (root / arm / "episodes.jsonl").write_text("\n".join(json.dumps(x) for x in ep))
        (root / "eval-rows-refill.json").write_text(json.dumps(ev))
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        res = A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        self.assertEqual(res["analysed_games"], ["sandstorm_cla_go", "inexor"])
        # the same early end with no game end reason is a fault: the game leaves
        ep = [json.loads(x) for x in (root / "split_v3" / "episodes.jsonl").read_text().splitlines()]
        for x in ep:
            x.pop("done_reason", None)
        (root / "split_v3" / "episodes.jsonl").write_text("\n".join(json.dumps(x) for x in ep))
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out"), draws=2000)

    def test_missing_armed_output_needs_leave_rule(self):
        self.build(games=("openfire", "inexor"))
        (self.tmp / "full" / "inexor" / "armed" / "eval-rows-refill.json").unlink()
        man = self.tmp / "man.json"
        A.make_manifest(str(self.tmp / "plan.json"), str(man))
        with self.assertRaises(A.Refused):
            A.analyse(str(man), str(self.tmp / "out"), draws=2000)
        res = A.analyse(str(man), str(self.tmp / "out"), apply_leave_rule=True, draws=2000)
        self.assertIn("inexor", res["games_left"])

    def test_kept_must_be_confirmed(self):
        with self.assertRaises(A.Refused):
            A.check_list("g", {"game": "g", "confirmed": ["a"], "P": ["a"], "R": [], "RP": []}, ["a", "b"], kept=["b"])

    def test_reserved_closed_group_refused(self):
        self.build(games=("openfire",))
        u = self.tmp / "full" / "openfire" / "armed" / "unit-f4.json"
        rec = json.loads(u.read_text())
        base = A.GAMES["openfire"][2]
        rec["unit"]["groups"] = list(range(base + 60080, base + 60090))
        u.write_text(json.dumps(rec))
        with self.assertRaises(A.Refused):
            A.make_manifest(str(self.tmp / "plan.json"), str(self.tmp / "man.json"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
