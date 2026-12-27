"""Speak a text in a voice cloned from a short reference recording, offline.

Runs inside the cloning venv, normally through ``clone_voice.sh``, which starts it in a sandbox
without network access. The model is Chatterbox Multilingual (Resemble AI, MIT) with its
Portugal Portuguese checkpoint, so ``--language pt`` gives European Portuguese.

    video clone <out>/voice/reference-pt.wav text.txt out.wav
"""
import argparse
import logging
import re
import time
import warnings
from pathlib import Path

warnings.simplefilter("ignore")  # the model's libraries warn about their own deprecations on import

import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import torch  # noqa: E402
from chatterbox.models.s3gen import S3Gen  # noqa: E402
from chatterbox.models.t3 import T3  # noqa: E402
from chatterbox.models.t3.modules.t3_config import T3Config  # noqa: E402
from chatterbox.models.tokenizers import MTLTokenizer  # noqa: E402
from chatterbox.models.voice_encoder import VoiceEncoder  # noqa: E402
from chatterbox.mtl_tts import ChatterboxMultilingualTTS  # noqa: E402
from safetensors.torch import load_file  # noqa: E402

PAUSE_S = 0.3  # between sentences, as the reference voice is given one sentence at a time


def sentences(text: str) -> list[str]:
    """One sentence per synthesis call: the model drifts on long inputs."""
    return [s.strip() for s in re.split(r"(?<=[.!?…])\s+", " ".join(text.split())) if s.strip()]


def load(models: Path, t3_name: str) -> ChatterboxMultilingualTTS:
    """``ChatterboxMultilingualTTS.from_local``, except that the V3 decoder checkpoint omits two
    buffers the tokenizer computes itself (its mel filters and window), which a strict load rejects."""
    voice = VoiceEncoder()
    voice.load_state_dict(torch.load(models / "ve.pt", map_location="cpu", weights_only=True))
    t3 = T3(T3Config.multilingual())
    t3.load_state_dict(load_file(models / t3_name))
    decoder = S3Gen()
    absent = decoder.load_state_dict(torch.load(models / "s3gen.pt", map_location="cpu", weights_only=True), strict=False)
    stray = [k for k in absent.missing_keys if not k.startswith("tokenizer.")] + list(absent.unexpected_keys)
    assert not stray, f"decoder checkpoint does not match the model: {stray}"
    tokenizer = MTLTokenizer(str(models / "grapheme_mtl_merged_expanded_v1.json"))
    return ChatterboxMultilingualTTS(t3.eval(), decoder.eval(), voice.eval(), tokenizer, "cpu")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("reference", type=Path, help="10 to 30 s of the voice to clone (WAV)")
    parser.add_argument("text", type=Path, help="text file to speak")
    parser.add_argument("out", type=Path, help="WAV to write")
    parser.add_argument("--models", type=Path, required=True, help="folder with the checkpoints")
    parser.add_argument("--t3", default="t3_pt_pt.safetensors", help="text-to-token checkpoint in --models")
    parser.add_argument("--language", default="pt")
    parser.add_argument("--exaggeration", type=float, default=0.5, help="expressiveness (0.5 is neutral)")
    parser.add_argument("--cfg", type=float, default=0.5, help="adherence to the reference's pace; lower is slower")
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--seed", type=int, default=0, help="same seed, same take")
    args = parser.parse_args()

    logging.getLogger("chatterbox").setLevel(logging.ERROR)  # it warns about languages this text does not use
    torch.manual_seed(args.seed)
    model = load(args.models, args.t3)
    model.prepare_conditionals(str(args.reference), exaggeration=args.exaggeration)
    pause, takes, began = np.zeros(int(PAUSE_S * model.sr), dtype=np.float32), [], time.time()
    for sentence in sentences(args.text.read_text()):
        wav = model.generate(sentence, language_id=args.language, exaggeration=args.exaggeration, cfg_weight=args.cfg,
                             temperature=args.temperature)
        takes += [wav.squeeze(0).numpy().astype(np.float32), pause]
        print(f"{len(takes[-2]) / model.sr:5.1f} s  {sentence}", flush=True)
    audio = np.concatenate(takes[:-1])
    sf.write(args.out, audio, model.sr, subtype="PCM_16")
    print(f"{args.out}: {len(audio) / model.sr:.1f} s of speech in {time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
