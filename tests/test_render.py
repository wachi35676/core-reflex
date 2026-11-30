"""Renderer choice for browser games (H487): default leaves the command line alone, gpu swaps SwiftShader for ANGLE on D3D11."""
from core_reflex import render

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
ARGV = [EDGE, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--mute-audio", "about:blank"]


def test_default_unchanged():
    assert render.rewrite(ARGV, "swiftshader") == ARGV
    assert render.rewrite(["wsl", "--use-angle=swiftshader"], "gpu") == ["wsl", "--use-angle=swiftshader"]


def test_gpu_rewrite():
    out = render.rewrite(ARGV, "gpu")
    assert out[0] == EDGE and out[1] == "--use-angle=d3d11" and out[-1] == "about:blank"
    assert not any("swiftshader" in x for x in out) and "--mute-audio" in out and "--headless=new" in out


def test_mode_for(monkeypatch):
    monkeypatch.delenv("CORE_RENDER", raising=False)
    assert render.mode_for({}) == "swiftshader" and render.mode_for({"render": "gpu"}) == "gpu"
    monkeypatch.setenv("CORE_RENDER", "gpu")
    assert render.mode_for({}) == "gpu"


def test_ballpoint_breach_renders_on_gpu(monkeypatch):
    from core_reflex import games as G
    monkeypatch.delenv("CORE_RENDER", raising=False)
    assert G.GAMES["ballpoint_breach"]["render"] == "gpu"
    assert render.mode_for(G.GAMES["ballpoint_breach"]) == "gpu"
