# Released checkpoints

This directory contains final full-training refits for classification (`trial_167`) and regression (`trial_071`) under seeds 40–44. Every checkpoint includes branch-specific preprocessing arrays and neural weights; no external scaler or PCA file is required.

Checkpoint files are trusted local PyTorch artifacts containing tensors, NumPy arrays, and dictionaries. Verify `MANIFEST.sha256` before loading. Do not use `torch.load(..., weights_only=False)` on untrusted downloads.

The final test predictions produced by each checkpoint are in `results/predictions/`. Fold checkpoints and all 324 hyperparameter-search intermediates are deliberately omitted because they would make the repository impractically large; the registered code and precomputed input features are included so they can be regenerated.

