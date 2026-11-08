"""Mean-pooled ESM2 and ProtT5 feature extraction from FASTA files."""

import gc
import re
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from .constants import MAX_SEQUENCE_LENGTH, PLMS

ESM_CONFIG = {
    "esm2_t33": ("esm2_t33_650M_UR50D", 33),
    "esm2_t12": ("esm2_t12_35M_UR50D", 12),
}


def read_fasta(path: str | Path) -> list[tuple[str, str]]:
    records: list[tuple[str, str]] = []
    identifier = None
    sequence: list[str] = []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(">"):
            if identifier is not None:
                records.append((identifier, "".join(sequence).upper()))
            identifier = line[1:].split()[0]
            sequence = []
        else:
            if identifier is None:
                raise ValueError("FASTA sequence encountered before the first header")
            sequence.append(line.replace(" ", ""))
    if identifier is not None:
        records.append((identifier, "".join(sequence).upper()))
    if not records:
        raise ValueError("No FASTA records found")
    ids = [item[0] for item in records]
    if len(ids) != len(set(ids)):
        raise ValueError("FASTA identifiers must be unique")
    return records


def _clean(sequence: str, model_name: str) -> str:
    sequence = sequence.replace("*", "")[:MAX_SEQUENCE_LENGTH]
    if model_name == "prot_t5":
        return re.sub(r"[UZOB]", "X", sequence)
    return re.sub(r"[^ACDEFGHIKLMNPQRSTVWYX]", "X", sequence)


def _extract_esm(
    records: list[tuple[str, str]], model_name: str, device: torch.device
) -> np.ndarray:
    try:
        import esm
    except ImportError as exc:
        raise ImportError("Install feature dependencies with: pip install -e .[features]") from exc
    loader_name, layer = ESM_CONFIG[model_name]
    model, alphabet = getattr(esm.pretrained, loader_name)()
    model = model.to(device).eval()
    converter = alphabet.get_batch_converter()
    output = []
    for identifier, raw_sequence in records:
        sequence = _clean(raw_sequence, model_name)
        if not sequence:
            raise ValueError(f"Sequence {identifier!r} is empty after cleaning")
        _, _, tokens = converter([(identifier, sequence)])
        tokens = tokens.to(device)
        with torch.inference_mode():
            representation = model(tokens, repr_layers=[layer], return_contacts=False)[
                "representations"
            ][layer][0, 1 : len(sequence) + 1]
        output.append(representation.mean(dim=0).cpu().numpy().astype(np.float32))
    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return np.stack(output)


def _extract_prott5(
    records: list[tuple[str, str]], device: torch.device
) -> np.ndarray:
    try:
        from transformers import T5EncoderModel, T5Tokenizer
    except ImportError as exc:
        raise ImportError("Install feature dependencies with: pip install -e .[features]") from exc
    model_name = "Rostlab/prot_t5_xl_half_uniref50-enc"
    tokenizer = T5Tokenizer.from_pretrained(model_name, do_lower_case=False)
    model = T5EncoderModel.from_pretrained(model_name).to(device).eval()
    output = []
    for identifier, raw_sequence in records:
        sequence = _clean(raw_sequence, "prot_t5")
        if not sequence:
            raise ValueError(f"Sequence {identifier!r} is empty after cleaning")
        encoded = tokenizer([" ".join(sequence)], add_special_tokens=True)
        input_ids = torch.tensor(encoded["input_ids"], device=device)
        attention = torch.tensor(encoded["attention_mask"], device=device)
        with torch.inference_mode():
            hidden = model(input_ids=input_ids, attention_mask=attention).last_hidden_state
        output.append(hidden[0, : len(sequence)].mean(dim=0).cpu().numpy().astype(np.float32))
    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return np.stack(output)


def extract_fasta_features(
    fasta: str | Path,
    output_dir: str | Path,
    prefix: str,
    models: list[str] | tuple[str, ...] = PLMS,
    device: str = "cpu",
) -> None:
    unknown = set(models).difference(PLMS)
    if unknown:
        raise ValueError(f"Unsupported PLMs: {sorted(unknown)}")
    records = read_fasta(fasta)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    metadata = pd.DataFrame(
        {
            "sample_id": [item[0] for item in records],
            "sequence": [_clean(item[1], "esm2_t33") for item in records],
            "length": [min(len(item[1].replace("*", "")), MAX_SEQUENCE_LENGTH) for item in records],
        }
    )
    metadata.to_csv(destination / f"{prefix}_metadata.csv", index=False)
    resolved_device = torch.device(device)
    for name in models:
        array = (
            _extract_prott5(records, resolved_device)
            if name == "prot_t5"
            else _extract_esm(records, name, resolved_device)
        )
        np.save(destination / f"{prefix}_{name}.npy", array, allow_pickle=False)

