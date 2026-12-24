"""Check that each model tells unrelated inputs apart. Run: python -m tests.test_model

Needs the downloaded audio and models.
"""
from semblo.model import MODELS, Clap
from semblo.sanity import check_model

for name in MODELS:
    check_model(Clap(name))
    print(f"{name}: sanity check OK")
