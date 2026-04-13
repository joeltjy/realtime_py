"""Models for jamming mode."""

from realtime_py.utils.tokenization_functions import FUNCTIONS
from realtime_py.models.amt_base import AMTBaseModel

MODELS = {
    "AMT_BASE": AMTBaseModel(),
}

TOKENIZERS = {
    "AMT_TOKENIZE": FUNCTIONS["AMT_TOKENIZE"],
}