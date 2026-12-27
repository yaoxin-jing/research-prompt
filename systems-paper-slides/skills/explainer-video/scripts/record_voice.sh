#!/usr/bin/env bash
# Record the reference clip that clone_voice.sh clones a narration voice from.
#
#   video record pt                 # show the passage, record from the default microphone
#   video record en
#   video record pt --from take.m4a # use a recording made elsewhere (a phone, Audacity)
#   video record pt --redo          # process the last take again
#
# Writes <out>/voice/reference-<language>.wav (background noise removed, trimmed, mono,
# 48 kHz, peak at -3 dB), keeps the untouched take beside it, and reports whether the clip is long,
# loud and quiet enough. The clone copies whatever the reference holds, noise included.
# <out> must be ignored by git: a voice recording never belongs in the repository.
set -euo pipefail

language="${1:-}"; [ "$language" = pt ] || [ "$language" = en ] || { sed -n '2,12p' "$0"; exit 2; }
here="$(cd "$(dirname "$0")" && pwd)"
voices="$("${EXPLAINER_VIDEO_HOME:-$HOME/.cache/explainer-video}/venv/bin/python" "$here/project.py" out)/voice"; mkdir -p "$voices"
raw="$voices/reference-$language-raw.wav"; clip="$voices/reference-$language.wav"

passage_pt='Olá. Hoje vou explicar uma ideia simples: e se o sistema tratasse das falhas por nós?
Quando uma máquina avaria, perdemos trabalho, esperamos e voltamos a calcular o que já
tínhamos feito. Funciona, mas é lento, e cada sistema resolve o problema à sua maneira.
A ideia é guardar só o necessário e saber exatamente de onde recomeçar.
O resto é automático: o plano, a ordem dos passos e o momento de continuar.
Parece magia? Não é. São apenas dependências, descritas com cuidado.'
passage_en='Hi. Today I want to explain a simple idea: what if the system handled failures for us?
When a machine breaks, we lose work, we wait, and we compute again what we had already done.
It works, but it is slow, and every system solves the problem its own way.
The idea is to keep only what is needed, and to know exactly where to start again.
The rest is automatic: the plan, the order of the steps and the moment to carry on.
Does it sound like magic? It is not. It is just dependences, described with care.'

edge=0.4  # cut from each end of a microphone take: the Enter key and the recorder's start pop
if [ "${2:-}" = --from ]; then
    ffmpeg -v error -y -i "${3:?--from needs a file}" -ac 1 -ar 48000 "$raw"
    edge=0
elif [ "${2:-}" = --redo ]; then
    [ -f "$raw" ] || { echo "no take to process again: $raw" >&2; exit 1; }
else
    passage="passage_$language"
    printf '\nRead this aloud, at the pace and energy you want the narration to have:\n\n%s\n\n' "${!passage}"
    printf 'Tips: a quiet room, the microphone a hand span from your mouth, no headset microphone over\n'
    printf 'Bluetooth. Wait a second after pressing Enter, then read: the first ten seconds shape the voice most.\n'
    printf 'Microphone: %s\n\n' "$(pactl get-default-source 2>/dev/null || echo default)"
    read -r -p 'Press Enter to start recording.' _
    pw-record --rate 48000 --channels 1 --format s16 "$raw" &
    recorder=$!
    read -r -p 'Recording. Press Enter when you have finished.' _
    kill -INT "$recorder"; wait "$recorder" 2>/dev/null || true
fi

measure() {  # FILE NAME: one figure from ffmpeg's statistics over 50 ms windows
    ffmpeg -v info -i "$1" -af astats=length=0.05:measure_perchannel=none -f null - 2>&1 | sed -n "s/.*$2: //p" | tail -1
}

work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
length="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$raw")"
ffmpeg -v error -y -i "$raw" -af "atrim=start=$edge:end=$(awk -v l="$length" -v e="$edge" 'BEGIN { print l - e }'),asetpts=N/SR/TB" \
    -ac 1 -ar 48000 "$work/cut.wav"
peak="$(measure "$work/cut.wav" 'Peak level dB')"
clipped="$(measure "$work/cut.wav" 'Peak count')"  # samples at the peak: a handful is a plosive, hundreds is clipping
before="$(awk -v a="$(measure "$work/cut.wav" 'RMS peak dB')" -v b="$(measure "$work/cut.wav" 'RMS th*rough dB')" 'BEGIN { printf "%.0f", a - b }')"

# Remove the background noise, cut rumble below the voice, trim silence at both ends and bring the
# peak to -3 dB. No compression: it would change the dynamics the model copies.
"$here/clean_voice.sh" "$work/cut.wav" "$work/clean.wav" >/dev/null 2>&1 || { echo "denoising failed: run $here/clean_voice.sh by hand" >&2; exit 1; }
trim='silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15'
filters="highpass=f=70,$trim,areverse,$trim,areverse"
gain="$(awk -v p="$(ffmpeg -v info -i "$work/clean.wav" -af "$filters,volumedetect" -f null - 2>&1 | sed -n 's/.*max_volume: \(.*\) dB/\1/p')" \
    'BEGIN { printf "%.1f", -3 - p }')"
ffmpeg -v error -y -i "$work/clean.wav" -af "$filters,volume=${gain}dB" -ac 1 -ar 48000 -c:a pcm_s16le "$clip"

seconds="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$clip")"
printf '\n%s\n  length      %.1f s\n  peak        %.1f dB as recorded\n  background  %s dB below your loudest speech as recorded, removed in the clip\n' \
    "$clip" "$seconds" "$peak" "$before"
awk -v s="$seconds" -v p="$peak" -v c="$clipped" -v n="$before" 'BEGIN {
    over = p > -0.5 && c > 50
    if (s < 15) print "  too short: read the whole passage (aim for 25 to 40 s)"
    if (over) print "  clipped: lower the input volume or move back, and record again"
    if (p < -30) print "  very quiet: raise the input volume or move closer, and record again"
    if (n < 40) print "  noisy as recorded: the cleaned clip works, but a quieter room or a closer microphone will sound more like you"
    if (s >= 15 && !over && p >= -30 && n >= 40) print "  looks usable"
}'
printf '\nListen to it, then:  video clone %s TEXT.txt OUT.wav\n' "$clip"
