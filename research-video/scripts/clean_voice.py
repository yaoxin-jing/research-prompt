"""Remove background noise from a speech recording, offline, with DeepFilterNet 3.

Runs inside the denoising venv, normally through ``clean_voice.sh``, which starts it in a sandbox
without network access. Used on the reference clip before cloning (the clone copies whatever
noise the reference has) and on the cloned narration after it.
"""
import sys
import warnings

warnings.simplefilter("ignore")

import soundfile as sf  # noqa: E402
import torch  # noqa: E402
from df.enhance import enhance, init_df  # noqa: E402
from torchaudio.functional import resample  # noqa: E402

source, target, models = sys.argv[1:4]
model, state, _ = init_df(model_base_dir=models, log_level="ERROR", log_file=None)
samples, rate = sf.read(source, dtype="float32", always_2d=True)  # not torchaudio.load: its sox backend crashes here
audio = torch.from_numpy(samples.mean(axis=1)).unsqueeze(0)
if rate != state.sr():
    audio = resample(audio, rate, state.sr())
sf.write(target, enhance(model, state, audio).squeeze(0).numpy(), state.sr(), subtype="PCM_16")
print(f"{target}: {audio.shape[-1] / state.sr():.1f} s cleaned")
