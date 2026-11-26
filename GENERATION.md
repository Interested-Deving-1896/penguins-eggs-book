# Documentation generation identity

## Status

This repository is the downstream documentation book for the **legacy Penguins-eggs generation**.

The existing book history, chapters, assets, attribution, and current automation are preserved. This declaration does not rename the GitHub repository and does not modify the upstream-owned book.

## Software source

- Downstream software repository: [Interested-Deving-1896/penguins-eggs](https://github.com/Interested-Deving-1896/penguins-eggs)
- Legacy development line: `all-features`
- Legacy upstream source: [pieroproietti/penguins-eggs-legacy](https://github.com/pieroproietti/penguins-eggs-legacy)
- Upstream legacy branch: `master`

The current documentation synchronization workflow in this repository checks out the downstream legacy software repository at `all-features` by default and copies its `docs/` subdirectories into this book. This is intentionally a legacy-generation mapping. Do not repoint it at the modern-generation software repository.

## Separation from the modern book

The modern generation must have a separate repository, source mapping, documentation-sync workflow, validation pipeline, and publication target. No modern-generation sync may write into this repository, and no legacy-generation sync may write into the modern book.

The proposed modern book repository is `Interested-Deving-1896/penguins-eggs-book`. The proposed legacy book identity is `Interested-Deving-1896/penguins-eggs-legacy-book`; repository renaming should happen only after the modern copy has been created and its content/history have been verified.

## Preservation and upstream policy

- Preserve this repository's existing Git history, branches, content, assets, licensing, and contributor attribution.
- Treat `pieroproietti/penguins-eggs-book` as read-only source material.
- Do not push commits, branches, tags, or releases to any `pieroproietti` repository.
- Any future reverse-upstream operation requires a separate explicit authorization and must satisfy the generation's main-branch integration gate.
- Do not publish or deploy documentation as part of the repository split until the two generation-specific targets and their build checks are verified.

## README/docs engine

This book is intended to be the canonical Markdown documentation source and generated documentation target for the legacy software generation. The final integration should provide:

- reproducible documentation builds from Markdown;
- a checked-in generation manifest and canonical source/ref metadata;
- link, navigation, and generated-output validation in CI;
- isolated documentation synchronization from the legacy software repository only;
- explicit links from the legacy software README to this book.

The exact generator and publication workflow should be selected after auditing the existing book configuration and the shared README repository's implementation; this declaration does not assume that the book currently uses the same generator.
