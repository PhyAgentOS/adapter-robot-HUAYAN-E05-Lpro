import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_safety_clip_clamps_with_margin():
    module = _load(ROOT / "examples/03_workflows/homomorphic_control/safety_clip.py")
    assert module.clamp_joints_deg([20.0], [(-10.0, 10.0)], margin_deg=2.0) == [8.0]
    assert module.clamp_joints_deg([-20.0], [(-10.0, 10.0)], margin_deg=2.0) == [-8.0]
    assert module.clamp_joints_deg([0.0], [(-10.0, 10.0)], margin_deg=2.0) == [0.0]


def test_compare_summary_detects_error():
    module = _load(ROOT / "examples/03_workflows/homomorphic_control/compare_homomorphic.py")
    ok = module.summary([[0.0, 0.0]], [[0.1, 0.05]], tolerance_deg=1.0)
    assert ok["passed"] is True
    bad = module.summary([[0.0, 0.0]], [[2.0, 0.0]], tolerance_deg=1.0)
    assert bad["passed"] is False
