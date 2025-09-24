from agents.common.schema import Side, Signal, TradeIntent
from agents.compliance_agent.agent import ComplianceAgent
from agents.debate.node import DebateNode
from agents.risk_agent.agent import RiskAgent, RiskConfig


def test_risk_scaling():
    risk = RiskAgent(RiskConfig(max_pos=50.0, var_cap=0.01))
    # Large base size should be scaled
    ri, alert = risk.assess("AAPL", Side.BUY, base_size=1000.0, price=100.0)
    assert ri is not None
    assert abs(ri.size) <= 50.0


def test_compliance_block():
    comp = ComplianceAgent(whitelist=["AAPL"], restricted_words=["ban"])
    intent = TradeIntent(
        symbol="AAPL", side=Side.BUY, size=10, notes="this might ban feature"
    )
    alert = comp.check(intent)
    assert alert is not None and alert.level == "BLOCK"


def test_debate_aggregate():
    s1 = Signal(symbol="AAPL", direction=Side.BUY, confidence=0.8)
    s2 = Signal(symbol="AAPL", direction=Side.SELL, confidence=0.2)
    ti = DebateNode(default_size=10.0).aggregate([s1, s2])
    assert ti is not None
    assert ti.side == Side.BUY
