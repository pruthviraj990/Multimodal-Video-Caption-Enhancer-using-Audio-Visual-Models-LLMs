from app.pipeline.orchestrator import Orchestrator
def test_orch():
    o = Orchestrator()
    res = o.process(__file__)
    assert "video_id" in res
