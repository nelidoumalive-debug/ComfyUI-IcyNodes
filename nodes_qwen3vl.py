"""Icy Qwen3-VL Captioner — caption images with a Qwen3-VL text encoder loaded by ComfyUI.

Feed it the CLIP output of a Load CLIP node pointing at a Qwen3-VL text encoder
(e.g. qwen3vl_4b_fp8_scaled.safetensors, default type). Tokenization, vision,
sampling, and VRAM management all run through ComfyUI's own text encoder
pipeline - no transformers install and no external server needed.
"""

import time

import comfy.model_management as model_management

DEFAULT_SYSTEM_PROMPT = (
    "You are an expert image captioner. Describe the given image accurately and concisely: "
    "cover the subject, action, setting, style, and notable details. "
    "Do not speculate about what you cannot see. Output only the caption text."
)


def _strip_thinking(text):
    # Reasoning may be left open when max_new_tokens cut it short.
    if "</think>" in text:
        head, _, tail = text.partition("</think>")
        if "<think>" in head:
            return tail.strip()
    return text.replace("<think>", "").strip()


def _has_image_embed(tokens):
    for chunk in next(iter(tokens.values())):
        for token in chunk:
            if isinstance(token[0], dict) and token[0].get("type") == "image":
                return True
    return False


class Qwen3VLCaptioner:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "clip": ("CLIP", {"tooltip": "Qwen3-VL text encoder from a Load CLIP node (e.g. qwen3vl_4b_fp8_scaled / qwen3vl_8b_fp8_scaled with the default type)."}),
                "image": ("IMAGE", {"tooltip": "Image or image batch. Feed a batch from Icy MultiRef Loader (its first output) or any node that produces one."}),
                "system_prompt": (
                    "STRING",
                    {"multiline": True, "default": DEFAULT_SYSTEM_PROMPT, "tooltip": "System message telling the model how to caption. Steer style here (e.g. booru tags, one-line alt text)."},
                ),
                "user_prompt": (
                    "STRING",
                    {"multiline": True, "default": "Describe this image.", "tooltip": "User message sent together with the image(s). With multiple images, refer to them in order (the first image, the second image...)."},
                ),
                "processing": (
                    ["together", "separately"],
                    {"default": "together", "tooltip": "together: every image goes into one prompt for a unified result (e.g. identity from the first image, style from the second). separately: one result per image, joined with newlines."},
                ),
                "max_new_tokens": ("INT", {"default": 512, "min": 16, "max": 8192, "tooltip": "Caption length budget."}),
                "temperature": (
                    "FLOAT",
                    {"default": 0.2, "min": 0.0, "max": 2.0, "step": 0.01, "display": "slider", "tooltip": "0.0 = greedy/deterministic captions. Higher = more variety."},
                ),
                "seed": ("INT", {"default": 0, "min": 0, "max": 2147483647, "control_after_generate": True, "tooltip": "Sampling seed, used when temperature > 0."}),
                "strip_thinking": ("BOOLEAN", {"default": True, "tooltip": "Strip <think>...</think> reasoning from the output. Only thinking-capable models produce it."}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("caption",)
    FUNCTION = "caption"
    CATEGORY = "ICYLM/Qwen3-VL"

    def _describe(self, clip, images, system_prompt, user_prompt, sampling, max_new_tokens, temperature, seed, strip_thinking):
        tokens = clip.tokenize(
            user_prompt,
            image=images,
            system_prompt=system_prompt,
            # thinking=True keeps the template free of the injected empty
            # <think> block, which derails instruct shards once a system
            # turn is present (they answer with a bare "user" turn).
            thinking=True,
            min_length=1,
        )
        if not _has_image_embed(tokens):
            raise RuntimeError(
                "The connected CLIP did not accept the image - load a vision-language text encoder "
                "(e.g. qwen3vl_4b_fp8_scaled.safetensors or qwen3vl_8b_fp8_scaled.safetensors) "
                "with a Load CLIP node."
            )
        generated = clip.generate(
            tokens,
            do_sample=sampling,
            max_length=int(max_new_tokens),
            # Greedy argmax is temperature-invariant, and 0.0 would divide the
            # logits by zero inside the sampler.
            temperature=float(temperature) if sampling else 1.0,
            seed=int(seed),
        )
        text = clip.decode(generated)
        if strip_thinking:
            text = _strip_thinking(text)
        return text.strip()

    def caption(self, clip, image, system_prompt, user_prompt, processing, max_new_tokens, temperature, seed, strip_thinking):
        sampling = float(temperature) > 0.0
        started = time.time()
        if processing == "together":
            model_management.throw_exception_if_processing_interrupted()
            caption = self._describe(clip, image, system_prompt, user_prompt, sampling, max_new_tokens, temperature, seed, strip_thinking)
            print(f"[ICYQW] captioned {image.shape[0]} image(s) together in {time.time() - started:.1f}s", flush=True)
            return (caption,)

        captions = []
        for i in range(image.shape[0]):
            model_management.throw_exception_if_processing_interrupted()
            captions.append(self._describe(clip, image[i : i + 1], system_prompt, user_prompt, sampling, max_new_tokens, temperature, seed, strip_thinking))
        print(f"[ICYQW] captioned {len(captions)} image(s) in {time.time() - started:.1f}s", flush=True)
        return ("\n".join(captions),)


NODE_CLASS_MAPPINGS = {
    "Qwen3VLCaptioner": Qwen3VLCaptioner,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Qwen3VLCaptioner": "❄️ Icy Qwen3-VL Captioner (icekiub)",
}
