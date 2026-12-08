# Kaggle replication

No GPU is needed for the current digits/SmallMLP pilot: all 120 local configurations completed in about 192 seconds of grid time. The user prefers local CPU execution. The original pilot used local CPU for the fixed held-out grid. Kaggle is optional for a later cross-environment replay, not a required step or a new-seed confirmation.

1. Attach `asfl_exclusion_research.zip` to a Kaggle notebook as a **private** dataset.
2. Import `replicate_pilot.ipynb`; enable Internet for missing dependencies. CPU is the default. The notebook can use CUDA by changing its explicit device variable, but hardware/version changes may alter numeric trajectories.
3. Run the validation cell once. Keep any failures and stop if it fails.
4. Run the held-out seed grid and download `asfl_heldout_results.zip`. This single ZIP includes results, configuration and full execution/validation logs.

The notebook has not been executed on Kaggle by this agent. Its code cells were syntax checked and its source bundle receives a local packaging smoke test. Kaggle authentication/upload are not performed. The archive contains public baseline source, research code/configurations and license; it excludes the private proposal PDFs, environment and previous result directories.

Do not count these future results as completed experiments. A suitable real IoT dataset and faithful published comparators still require integration before a conference submission.

The loader accepts either the original ZIP or files automatically extracted by Kaggle; both input paths were checked locally. Keep both the dataset and notebook private.
