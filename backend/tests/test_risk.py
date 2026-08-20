from app.services.risk import risk_from_probability
def test_risk_thresholds():
    assert risk_from_probability(.10)[1]=='LOW'
    assert risk_from_probability(.40)[1]=='MEDIUM'
    assert risk_from_probability(.70)[1]=='HIGH'
    assert risk_from_probability(.90)[1]=='CRITICAL'
