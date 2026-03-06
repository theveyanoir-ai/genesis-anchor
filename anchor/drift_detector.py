class DriftDetector:
    def __init__(self, threshold: float = 0.4):
        self.threshold = threshold

    def calculate_drift(self, expected_outcome: str, actual_outcome: str) -> float:
        if not actual_outcome:
            return 1.0  # Max drift if no actual outcome

        expected_tokens = set(word.lower() for word in expected_outcome.split())
        actual_tokens = set(word.lower() for word in actual_outcome.split())

        if not expected_tokens:
            return 0.0 if not actual_tokens else 1.0 # If nothing was expected, no drift if nothing happened, else max drift

        common_tokens = len(expected_tokens.intersection(actual_tokens))
        all_tokens = len(expected_tokens.union(actual_tokens))

        if all_tokens == 0:
            return 0.0  # No tokens, no drift

        # Simple Jaccard-like index for similarity, then 1 - similarity for drift
        similarity = common_tokens / all_tokens
        drift = 1.0 - similarity
        return drift

    def detect_drift(self, expected_outcome: str, actual_outcome: str) -> bool:
        drift_score = self.calculate_drift(expected_outcome, actual_outcome)
        return drift_score > self.threshold
