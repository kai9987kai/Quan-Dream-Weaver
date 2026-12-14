# Quantum Dream Weaver 5

Open the downloaded HTML in a recent desktop browser. Each edition runs from one file. The two editions use the same generator, workspace, project format and export tools.

| Edition | Prompt handling |
| --- | --- |
| QuantumDreamWeaver.html | Includes the Universal Sentence Encoder Lite graph, vocabulary and all seven weight shards. The graph loads into memory when a prompt first needs it. |
| QuantumDreamWeaver-Compact.html | Starts with local word hashing. Selecting Universal Sentence Encoder requests its weights over the network. If the request fails, the studio identifies the fallback to local hashing. |

## Make a study

1. Choose a preset or one of the four renderers. Use Classic to work with the original v4 pixel output. The sliders redraw the current field. Use the small settings icon by Classic for latent dimensions, pixel size, RGB and compute backend.
2. Enter a seed and press Generate. Lock the seed to repeat a sample with the same model and settings. The shuffle button deliberately chooses another seed. To reproduce a specific result from search, playback or mixing, save a session and keep the model files when needed.
3. Open the palette picker to edit all seven colours or sample a local PNG, JPEG or WebP. The first colour sets the field background. Native RGB in Classic uses the three predicted channels directly.
4. Use the stack button by Generate for a batch. Select fresh samples, neighbours or palette studies. The ranked option puts the strongest score first.
5. Pin adds the current pattern to the local gallery. Like adds its architecture and visual latent to the evolution parent pool. The two actions are independent. Compare uses the previous edit by default. In the expanded gallery, choose the split icon on any item to set a comparison source.

## Explore and mix

- **Evolve** samples architectures within the selected ranges, evaluates nuances and can drift those ranges across epochs. Zero epochs runs until stopped. Short traversal interpolates between the first and last nuance. Use pause, stop or Escape. The score weights entropy, contrast, edge strength, mirror symmetry and brightness balance. Treat it as a texture measure. It cannot judge artistic quality, semantic relevance or originality.
- **Mix** captures the current visual latent at A or B. The dice produce fresh points. The active model and prompt interpret both points. Use linear, smoothstep or spherical interpolation. For a weight blend, select A, generate a twin, select B, then create an admixture. Different graph shapes cannot be mixed.
- **Latent map** samples a 3 × 3 neighbourhood around the active visual input. Two seeded random directions are orthogonalised and scaled to unit root mean square. Distance changes the step in each direction. Prompt coordinates stay fixed. Select a neighbour to adopt it, then reopen the map to continue walking.
- **Animation** uses a lower-resolution preview. Pause for a full-detail still. The motion settings support a repeating field, a continuous random walk, and a round trip between two latent points. A real-time recording depends on browser codec support and available compute. Its frame rate may be lower than the target.

## What is generated

The TensorFlow.js generator has the original dense blocks, dynamic trigonometric gates, optional residual branches and harmonic head. Its weights are initialised from a seed. The term “quantum” refers to the project name and trigonometric layer. No quantum hardware, training step or pretrained illustration model is involved.

Classic displays the predicted pixel grid. The other renderers use 16 signed projections of the neural field and a residual from the visual latent to vary their geometry. Silk accumulates light along sampled strands. Orbit uses twisted rings. Terrain uses layered ridgelines. Bloom traces radial curves. The optional pretrained sentence encoder supplies text features to the generator. Prompt words influence abstract patterns and do not guarantee depictions of specific objects.

## Save and restore

- Use **Project → Export session** for the current image, settings, gallery, reference, A/B points and recipes. For mixed or imported weights, also use **Save model** and allow three downloads. Restore those weights with **Load model** by selecting the model JSON, weights binary and metadata JSON together.
- Standard seeded v5 models can be rebuilt from the recipe. With mixed or imported weights, load the relevant three model files before recalling the associated pin. An older v4 session stores a PNG and metadata, so its pins reopen as still images. Original model files allow fresh inference, but a missing original latent cannot be reconstructed from a thumbnail.
- Undo history retains up to 40 edits during the current page session. The gallery retains the 36 most recent pins. A like queues up to 12 mutation parents. Browser-local data may be unavailable or cleared by browser settings. Export a session for a portable backup.
- Fit adapts the canvas to the workspace. Choose a fixed aspect ratio and the same backend, dimensions and app version when comparing renders. Floating-point results and browser rasterisation may vary across devices.
- PNG, JPEG and WebP can use a long edge up to 4096 pixels. Field modes redraw the geometry. Classic scales the original neural grid using nearest neighbours. A still can only be resampled. Large exports, high-resolution RGB models and keeping several weight sets can temporarily use substantial RAM.

The keyboard icon in the bottom bar opens the in-app guide. Keyboard controls include Space to generate, P for playback, L to like, G to pin, S for a quick PNG, F for focus view, Ctrl or Command with Z to undo and Escape to close or stop.

## Reproduce the checks

Keep the downloaded HTML beside the extracted verification folder. Run the following from the verification folder with Python 3.11 or later. The packages and Chromium need an initial installation. The browser tests themselves run offline.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python check.py ../QuantumDreamWeaver.html
python check.py ../QuantumDreamWeaver-Compact.html
python webgl.py ../QuantumDreamWeaver.html
```

An existing Chromium executable can be selected with the CHROMIUM environment variable. Set USE_SWIFTSHADER to 1 to request software WebGL for the browser test. The optional ffprobe check counts decodable frames if FFmpeg is installed.

The included v4 source has normalised LF line endings. The test harness reads it in a temporary directory, replaces its remote library references with the corresponding v5-embedded scripts and fixes the browser random stream for the v4 fixture. It generates a real model and session in v4. The parity test supplies the same weights and latent to Classic and compares the complete PNG data URLs. This comparison covers one fixture on the tested browser.

The JSON reports identify the tested files by SHA-256 and record the results, actual backend, durations and any uncaught errors. Some tests use generated seeds or time-based recording, so measured values can vary. A rerun writes the corresponding report locally. The delivered reports used headless Chromium on Linux. The regular suites exercise the CPU fallback when WebGL is unavailable. A separate backend test requests SwiftShader to exercise WebGL in software and compares all 9,216 outputs to the CPU reference at five successive backend changes. Physical GPU speed, native mobile browsers, clipboard permission and online model delivery in the compact edition are outside those checks.

The HTML includes third-party notices. See provenance.json for source locations and component hashes.
