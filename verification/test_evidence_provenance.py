"""Evidence provenance checks (KNOWN_ISSUES 1.2d): verdicts must be computed from data files."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "M12"))

from firas_fit import fit_all  # noqa: E402


def test_firas_fit_from_published_spectrum():
    r = fit_all()
    assert r["n_points"] == 43
    assert abs(r["T_bb_K"] - 2.725) < 0.002  # Fixsen et al. 1996
    assert r["chi2_bb"] / r["dof_bb"] < 1.5  # a blackbody fits the data
    assert abs(r["mu"]) < 9e-5 and abs(r["y"]) < 1.5e-5  # published 95% limits
    assert r["z_max_2sigma"] < 1e-3  # tired-light grey body eps = (1+z)^3 excluded


def test_cluster_benchmark_has_no_embedded_data():
    src = open(os.path.join(ROOT, "M14", "cluster_benchmark_clash.py"), encoding="utf-8").read()
    assert "CLASH_DATA = [" not in src
    if not os.path.isfile(os.path.join(ROOT, "M14", "data", "clash_tian2020.csv")):
        p = subprocess.run([sys.executable, os.path.join(ROOT, "M14", "cluster_benchmark_clash.py")],
                           capture_output=True, text=True)
        assert p.returncode != 0 and "not found" in p.stderr
