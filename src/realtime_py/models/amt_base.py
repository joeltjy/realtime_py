"""Base model for AMT."""

class AMTBaseModel:
    """Base model for AMT."""

    def __init__(self) -> None:
        self.model = None
        self.widgets = []

    def predict(self, notes: list[int]) -> list[int]:
        """Predict the next note."""
        return []
