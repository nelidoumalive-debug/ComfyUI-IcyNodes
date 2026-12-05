# ❄️ IcyNodes

All icekiub custom nodes in one pack. Merged from five standalone packs — **node names are unchanged**, so existing workflows load as-is.

| Node | Display name | From pack |
|---|---|---|
| `IcyImageLoader` | ❄️ Icy Image Loader (icekiub) | betterimage_loader |
| `IcyMultiRefLoader` | ❄️ Icy MultiRef Loader (icekiub) | betterimage_loader |
| `IcyVideoLoader` | ❄️ Icy Video Loader (icekiub) | betterimage_loader |
| `ICYLMStudioModels` | ❄️ Icy LM Studio Models (icekiub) | ICYLM |
| `ICYLMStudioMultimodalPrompt` | ❄️ Icy Multimodal Prompt (icekiub) | ICYLM |
| `ICYLMStudioModelControl` | ❄️ Icy Model Control (icekiub) | ICYLM |
| `ICYLMStudioSelectModel` | ❄️ Icy Select Model (icekiub) | ICYLM |
| `PromptListFromFolder` | ❄️ Icy Prompt List From Folder (icekiub) | comfyui-prompt-list-from-folder |
| `IcyMegapixelResize` | Icy Megapixel Resize | icymegapixelresize |
| `Qwen3VLCaptioner` | ❄️ Icy Qwen3-VL Captioner (icekiub) | new |
| — *(frontend-only)* | IcyHider sidebar + hide/blur previews | ComfyUI-IcyHider |

## What's inside

- **Icy Loaders** — image / multi-ref / video loaders with an interactive grid-gallery frontend (thumbnails, video preview streaming, drag-and-drop onto MultiRef). Backed by `/icy_loader/*` server routes.
- **Icy LM Studio** — query a local LM Studio (`/v1/models`) from ComfyUI: list models, multimodal prompt with live streaming status panel, model load/unload control, model pick by index.
- **IcyHider** — frontend-only extension: hide previews on selected node classes with sidebar controls, right-click hidden-state actions, cover/blur modes. Works in Classic and Nodes 2.0 renderers.
- **Icy Prompt List From Folder** — reads `.txt` files from a folder and outputs them as a prompt list (sort by name/modified/random).
- **Icy Megapixel Resize** — resize to an exact target megapixel count (aspect-preserving).
- **Icy Qwen3-VL Captioner** — caption or analyze images with a Qwen3-VL text encoder already loaded by ComfyUI. Connect a **Load CLIP** node (text encoder file, default type) straight into the captioner — generation runs through ComfyUI's own text encoder pipeline, no transformers install or LM Studio needed. Feed an image batch (e.g. the first output of **Icy MultiRef Loader**) and pick `together` to get one unified result across all images (face from image 1 rendered in the style of image 2, etc.) or `separately` for one caption per image.

## Install

Manual install: drop this folder into `ComfyUI/custom_nodes/` and `pip install -r requirements.txt`.

The Qwen3-VL captioner uses the text encoder safetensors you already have: load e.g. `qwen3vl_4b_fp8_scaled.safetensors` or `qwen3vl_8b_fp8_scaled.safetensors` with a **Load CLIP** node (default type) and connect its CLIP output to the captioner.

## Tests

```
python -m unittest discover tests
```
