![Mahoraga](assets/social/Mahoraga-banner.png)

# Mahoraga

Mahoraga is a research project exploring how local AI models can adapt to a task within the memory, energy and compute limits of a phone or laptop.

The goal is to keep a compact general model available offline, load specialist capabilities when needed and release them when memory is scarce. The current release is an experimental prototype by Rohit Kumar Gond.

## Start here

- [Local chat and coding assistant](Mahoraga-Chat/README.md) · Python, Ollama and local Qwen. Run `python3 Mahoraga-Chat/app.py` after setup.
- [Offline text recall](Mahoraga-Local.html) · download and open the HTML locally. This uses Mahoraga’s own small checkpoint.
- [Agent handoff](HANDOFF.md) · reproduction steps, current limits and next experiment.
- [Study 227](m227/README.md) · weight precision and recall.

Qwen generates conversational answers. The Mahoraga router learns from approved task labels. The earlier language model has a vocabulary of 49 tokens. These components have distinct capabilities.

## Brand assets

[Browse the 18 assets](assets/README.md) · [Download the repository ZIP](https://github.com/medevilunknown/Mahoraga/archive/refs/heads/main.zip)

Open `assets/index.html` after extracting the ZIP to preview and save individual files offline.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/marks/wordmark-gold.png">
  <img src="assets/marks/wordmark-black.png" width="240" alt="Mahoraga">
</picture>
