"""Constants fixed by the reported HemoPLM experiments."""

__version__ = "1.0.0"

PLMS = ("esm2_t33", "prot_t5", "esm2_t12")
PLM_DIMENSIONS = {"esm2_t33": 1280, "prot_t5": 1024, "esm2_t12": 480}
PLM_DISPLAY_NAMES = {
    "esm2_t33": "ESM2-t33 (650M)",
    "prot_t5": "ProtT5-XL",
    "esm2_t12": "ESM2-t12 (35M)",
}

CLASSIFICATION_THRESHOLD = 0.5
DEFAULT_SEEDS = (40, 41, 42, 43, 44)
MAX_SEQUENCE_LENGTH = 100

