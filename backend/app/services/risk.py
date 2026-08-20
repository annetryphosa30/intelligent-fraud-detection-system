def risk_from_probability(probability: float) -> tuple[float, str, str]:
    p = max(0.0, min(1.0, probability))
    score = round(p * 100, 2)
    if p >= 0.85:
        return score, "CRITICAL", "Potential Fraud"
    if p >= 0.60:
        return score, "HIGH", "Suspicious"
    if p >= 0.35:
        return score, "MEDIUM", "Suspicious"
    return score, "LOW", "Legitimate"
