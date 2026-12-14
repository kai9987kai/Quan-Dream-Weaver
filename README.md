# Quantum Dream Weaver — Studio 5

**An offline-capable neural generative art studio for exploring, evolving, blending and animating abstract visual worlds in your browser.**

[![Version](https://img.shields.io/badge/studio-5.0-7057d9)](QuantumDreamWeaver.html)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![TensorFlow.js](https://img.shields.io/badge/TensorFlow.js-browser-orange)](https://www.tensorflow.org/js)
[![Verification](https://img.shields.io/badge/verification-62%20full%20%7C%2060%20compact-blue)](QuantumDreamWeaver-Verification/README.md)

Quantum Dream Weaver combines seeded neural networks, quantum-inspired trigonometric modulation, procedural field rendering, optional language embeddings and interactive architecture search in a self-contained HTML application. Rather than asking a trained diffusion model to reproduce a familiar image, you explore the visual behaviour of randomly initialised generators, discover interesting latent regions, and curate your own evolving collection.

Studio 5 builds on v4.0 and the original v3.2.2 project, retaining the classic neural-pixel workflow while adding four field renderers, an expanded creative workspace, offline semantic conditioning, richer exploration, editable recipes, video recording and a reproducible browser verification suite.

## Get started

| Edition | Download | Text conditioning | File size |
| --- | --- | --- | ---: |
| **Full / offline** | [QuantumDreamWeaver.html](https://raw.githubusercontent.com/kai9987kai/Quan-Dream-Weaver/main/QuantumDreamWeaver.html) | Embedded Universal Sentence Encoder Lite or local word hashing | ~40.26 MB |
| **Compact** | [QuantumDreamWeaver-Compact.html](https://raw.githubusercontent.com/kai9987kai/Quan-Dream-Weaver/main/QuantumDreamWeaver-Compact.html) | Local hashing by default; optional semantic model download | ~2.59 MB |

Download either HTML file (save it locally if your browser shows source), then open it in a recent desktop browser. No installation, API key, account, package manager, build step or application server is required. Both editions share the same generator, workspace, project format and export tools. The full edition embeds the encoder graph, vocabulary and all seven weight shards; the compact edition is smaller and can work offline using local conditioning.

Alternatively:

```bash
git clone https://github.com/kai9987kai/Quan-Dream-Weaver.git
cd Quan-Dream-Weaver
```

Open `QuantumDreamWeaver.html` (or the compact edition) directly, or serve the directory locally:

```bash
python -m http.server 8000
```

Then open [http://localhost:8000/QuantumDreamWeaver.html](http://localhost:8000/QuantumDreamWeaver.html).

## Highlights

| Capability | What you can do |
| --- | --- |
| Neural generation | Generate seeded, untrained TensorFlow.js networks with dynamic gates, optional residual blocks and harmonic modulation. |
| Five renderers | Switch between Classic, Silk, Orbit, Terrain and Bloom. |
| Creative controls | Adjust detail, twist, glow, palettes, effects, aspect ratio and native RGB output. |
| Latent exploration | Map a 3 × 3 neighbourhood, capture A/B points, interpolate or animate. |
| Architecture evolution | Search architectures over multiple epochs, mutate parent designs, guide search with style references and rank results. |
| Weight admixture | Blend compatible generator weights and create a new model. |
| Workspace | Use presets, undo/redo, comparison wipe, focus mode, history, gallery and editable recipes. |
| Motion | Play a repeating field, continuous latent drift or A/B loop; record a video with supported browser codecs. |
| Export | Save PNG, JPEG or WebP images up to a 4096-pixel long edge, session JSON, model files and recordings. |
| Local compute | Choose CPU, embedded WASM or WebGL, with an explicit fallback when necessary. |

## Renderers

| Mode | Rendering approach |
| --- | --- |
| **Classic** | Original predicted neural pixel grid; supports native RGB and palette-mapped monochrome output. |
| **Silk** | Accumulates light along sampled strands to create flowing structures. |
| **Orbit** | Uses twisted rings and orbital forms. |
| **Terrain** | Produces layered ridgelines and landscape-like fields. |
| **Bloom** | Traces radial curves and organic, flower-like structures. |

The four field renderers derive their geometry from 16 signed projections of the neural output and a residual contribution from the visual latent. Detail, twist and glow redraw the current field without requiring another architecture search.

The palette editor supports seven custom colours and can extract colours from a local PNG, JPEG or WebP. The nine effect choices are None, Dream bloom, Contrast+, Posterize, Edge glow, Film grain, Chromatic, Mirror and Kaleidoscope.

## Creative workflow

1. Choose a preset or renderer and adjust the palette, detail, twist and glow.
2. Enter a text or numeric seed. Generate a new pattern; lock the seed to repeat a sample with the same model and settings.
3. Optionally enter a prompt such as `cosmic flow, ethereal ruins, bioluminescent circuitry`. Use the local encoder or Universal Sentence Encoder.
4. Open the latent map or generate a batch of new latents, nearby variations or palette studies.
5. Like promising outputs to queue evolution parents, or pin them independently to the gallery.
6. Set a style reference and use **Evolve** to search for new architectures.
7. Use **Mix** for interpolation or compatible weight blending, then compare results, animate or export.
8. Save a session and, where necessary, the three model files to preserve your work.

## Neural architecture and exploration

The generator is a classical, seeded neural network, not a pretrained image synthesis model or a quantum computer. Its architecture is sampled from configurable ranges for hidden blocks, units and modulation widths, with optional residual pathways and harmonic output modulation. The custom quantum-inspired layer uses trigonometric gates.

Conceptually:

```text
Visual latent + optional 512-dimensional text features
                         |
                         v
          Seeded TensorFlow.js generator
      Dense blocks / dynamic gates / residual paths
                 / harmonic modulation
                         |
                         v
                Predicted pixel field
                 /                 \
         Classic pixels       Field projections
                               / procedural geometry
                 \                 /
                  Palette and effects
                         |
                         v
                Canvas / score / export
```

The sentence encoder is pretrained, but the visual generator itself is randomly initialised. Prompts condition abstract patterns; they do not guarantee semantic accuracy or depictions of particular objects. The local word-hashing encoder is deterministic but is not equivalent to a learned semantic encoder.

### Evolve: architecture search

- Configure epochs, models per epoch and nuances per model. Zero epochs runs until stopped.
- Adjust mutation strength, exploration temperature, architecture ranges and style-reference bias.
- Like outputs to retain their architecture and visual latent as mutation parents.
- Optionally vary palettes and effects, auto-like above a threshold, traverse nuances and finish on the best-scoring output.
- Pause, resume or stop continuous search.

This is search and selection over generated architectures and inputs, not gradient-based visual model training. The five score components are entropy, contrast, edge strength, mirror symmetry and brightness balance. The combined score is a texture heuristic, not an objective measure of beauty, originality or prompt relevance.

### Mix: latent geometry and weight admixture

Capture visual latent A and B, or generate random endpoints. Choose linear, smoothstep or spherical interpolation. Both endpoints are interpreted by the active model and prompt.

The latent map samples nine neighbours along two seeded, orthogonalised directions around the active visual latent while holding the prompt coordinates fixed. Select a neighbour and continue exploring.

Weight admixture uses compatible architectures with matching tensor shapes. Select A, generate a twin, select B and choose the blend amount. For corresponding weights, the blend is:

```text
W_mix = (1 - alpha) * W_A + alpha * W_B
```

A mixed or imported model needs its original weight files for exact restoration; a seed alone cannot recreate arbitrary mixed weights.

## Workspace and controls

| Control | Purpose |
| --- | --- |
| Seed / lock / shuffle | Repeat a sample or deliberately choose another seed. |
| Latent size | Configure 4–128 visual latent dimensions. |
| Neural pixels | Configure the underlying neural grid, 16–256 pixels per side. |
| Native RGB | Predict three channels instead of palette mapping a single channel in Classic. |
| Compute backend | CPU, WebGL or WASM. |
| Batch | Generate 1–24 variations; optionally rank by score. |
| Interpolation | Linear, spherical or smoothstep. |
| Motion | Set playback route, loop duration and target FPS. |
| Comparison | Compare against a previous edit or chosen gallery item. |
| Pin / Like | Save to gallery / add an evolution parent, respectively. |

The workspace retains up to 40 undo-history edits during the current page session, 36 recent gallery pins and 12 liked mutation parents. Settings use browser-local storage; gallery persistence uses IndexedDB when available. Export a portable backup rather than relying solely on browser storage.

### Keyboard shortcuts

| Key | Action |
| --- | --- |
| Space | Generate |
| P | Play / pause |
| L | Like pattern |
| G | Pin to gallery |
| S | Quick PNG export |
| F | Focus view |
| Ctrl / Cmd + Z | Undo |
| Esc | Close or stop |
| ? | Studio help |

## Animation and export

Motion settings offer a seamless field loop, continuous latent drift or a round trip between A and B. Playback uses a lower-resolution preview; pause to restore a full-detail still. Recording uses the browser's MediaRecorder support (WebM or MP4 where supported). Real-time throughput and codec availability vary by device; the configured FPS is a target, not a guarantee.

Image exports support PNG, JPEG and WebP with canvas size or preset long-edge sizes from 1080 to 4096 pixels. Field modes redraw geometry at the export resolution. Classic uses nearest-neighbour scaling of the original neural grid, so a 4096-pixel export does not imply a 4096-pixel neural prediction. Imported stills can only be resampled. PNG clipboard copying is also available subject to browser permissions.

## Saving, loading and compatibility

| Export | Contents and purpose |
| --- | --- |
| **Project → Export session** | Workspace settings, current image, gallery, style reference, A/B points and recipes. |
| **Project → Save model** | TensorFlow.js architecture JSON, binary weights and metadata JSON. Keep all three files together. |
| **Image export** | A rendered artwork, not an editable neural generator. |
| **Recording** | A rendered motion sequence, subject to codec support. |

Use **Load model** and select all three model files together. Seeded standard v5 generators can be reconstructed from recipes; mixed or imported weights must be saved separately and loaded before recalling associated pins.

Studio 5 accepts v4 and v5 session JSON and can load original v4 model files. Older v4 session pins store a rendered image and metadata, so they reopen as stills. A missing original latent cannot be reconstructed exactly from a thumbnail. Use the same application version, backend, dimensions and aspect ratio for closer reproduction; floating-point operations and browser rasterisation may vary across platforms.

## Offline use, performance and privacy

The full edition embeds the runtime, semantic encoder assets and other required resources. Semantic weights load into memory when first needed. The compact edition can generate offline with local hashing; choosing Universal Sentence Encoder requests model assets over the network and falls back to local hashing if unavailable. Prompt inference is performed on-device.

For lower-powered hardware:

- Start with a 64 or 96 neural pixel grid, modest hidden widths and a small batch.
- Use palette-mapped monochrome rather than native RGB when appropriate.
- Compare CPU, WASM and WebGL on your device. WebGL performance depends on the browser, GPU and drivers.
- Increase render resolution only when exporting; large models, recordings and 4096-pixel exports can temporarily consume substantial RAM.
- If a model download appears incomplete, check that your browser allowed all three downloads.
- If browser storage is unavailable, use session and model exports.

A recent desktop Chromium browser is recommended. The included checks also cover narrow viewport layouts; native mobile browser behaviour, other browser engines, physical GPU performance and clipboard permissions are not comprehensively verified.

## Verification and reproducibility

The repository includes an independent runnable Playwright verification harness, the original v4 fixture, recorded JSON results and component provenance.

| Recorded check | Result |
| --- | --- |
| Full edition browser suite | [62 passed](QuantumDreamWeaver-Verification/results.json) |
| Compact edition browser suite | [60 passed](QuantumDreamWeaver-Verification/results-compact.json) |
| Original v4 UI identifiers | 66 retained; none missing in the recorded checks |
| Original v4 Classic rendering | Exact PNG data URL match for one fixture using identical weights and latent |
| 50% model admixture | Maximum absolute error ~1.49e-8 against independent elementwise calculation |
| WASM versus CPU | Maximum absolute error ~5.96e-8 in the recorded backend test |
| Software WebGL versus CPU | Maximum absolute error ~1.28e-6 across 9,216 output elements |
| Offline workflows | No HTTP requests during the recorded offline workflows |
| High-resolution export | 4096 × 4096 PNG verified |
| Responsive layouts | Six tested viewport sizes, from 320 × 650 to 1440 × 900 |

These are **repository-recorded results**, not a claim that every workflow or device has been exhaustively tested. The reports identify the application binaries by SHA-256 and record the test environment. The published runs used headless Chromium on Linux, including a separate SwiftShader software WebGL test. Physical GPU benchmarks, native mobile browsers, online compact encoder delivery and clipboard permissions are outside the reported coverage.

### Run the checks yourself

From the repository root, with Python 3.11+:

```bash
cd QuantumDreamWeaver-Verification
python -m pip install -r requirements.txt
python -m playwright install chromium
python check.py ../QuantumDreamWeaver.html
python check.py ../QuantumDreamWeaver-Compact.html
python webgl.py ../QuantumDreamWeaver.html
```

The initial dependency installation needs network access. The browser test workflows themselves run offline. An existing Chromium executable can be selected with the `CHROMIUM` environment variable; set `USE_SWIFTSHADER=1` to request software WebGL. FFmpeg/ffprobe is optional for decoding and counting video frames.

See the [verification guide](QuantumDreamWeaver-Verification/README.md), [backend results](QuantumDreamWeaver-Verification/backend-results.json), [SHA-256 checksums](QuantumDreamWeaver-Verification/SHA256SUMS.txt) and [dependency provenance](QuantumDreamWeaver-Verification/provenance.json) for details.

## Repository structure

```text
Quan-Dream-Weaver/
├── QuantumDreamWeaver.html
├── QuantumDreamWeaver-Compact.html
├── QuantumDreamWeaver-Verification/
│   ├── QuantumDreamWeaver-v4.html
│   ├── check.py
│   ├── webgl.py
│   ├── requirements.txt
│   ├── results.json
│   ├── results-compact.json
│   ├── backend-results.json
│   ├── provenance.json
│   ├── SHA256SUMS.txt
│   └── README.md
├── README.md
├── LICENSE
├── SECURITY.md
└── CODE_OF_CONDUCT.md
```

## Research directions

Potential future work, not implemented-feature claims:

- Multi-objective novelty and diversity search alongside texture scoring.
- Architecture lineage visualisation and reproducible evolution experiments.
- Multi-reference blending and prompt-space interpolation.
- Persistent model-weight library with portable, checksummed bundles.
- Tiled high-resolution rendering and deterministic frame-sequence export.
- Audio-reactive modulation and optional WebGPU acceleration.
- Controlled evaluation of semantic conditioning, numerical stability and cross-device performance.

## Contributing

Suggestions, reproducible bug reports and creative examples are welcome. When reporting a problem, include the edition, browser, compute backend, reproduction steps and seed or session where possible. Changes should preserve the Classic workflow and existing model/session compatibility, and include regression checks for affected features.

See [security reporting](SECURITY.md) and the [code of conduct](CODE_OF_CONDUCT.md).

## License and acknowledgements

Copyright © 2026 Kai Piper. Project source is licensed under the [MIT License](LICENSE). Bundled third-party components retain their respective licenses and notices; see the HTML notices and [provenance manifest](QuantumDreamWeaver-Verification/provenance.json).

Built with [TensorFlow.js](https://www.tensorflow.org/js), [Universal Sentence Encoder for TensorFlow.js](https://github.com/tensorflow/tfjs-models/tree/master/universal-sentence-encoder), browser Canvas APIs and open-source web technologies.

**Created by [Kai Piper](https://github.com/kai9987kai) · Experimental neural art, procedural rendering and interactive latent-space research.**
