"""Plan first, then optionally generate and mix an ElevenLabs screenplay."""
from hashlib import sha256
import json
from math import ceil, isfinite
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from time import time_ns

import numpy as np

from .audio import mix
from .audio.dialogue import Dialogue
from .rooftop import stage
from .screenplay import compile_script, export_plan
from .voice import _api


MODELS = {"eleven_multilingual_v2": 1, "eleven_flash_v2_5": .5, "eleven_turbo_v2_5": .5}


def decode(path):
    data = Dialogue.decode(path)
    if not len(data) or not np.isfinite(data).all() or np.max(np.abs(data)) < .00001:
        raise ValueError(f"Empty, silent or invalid audio in {path.name}")
    return data


def local_file(folder, filename):
    if not isinstance(filename, str) or not re.fullmatch(r"[\w.-]+\.(wav|mp3|flac|m4a)", filename, re.I):
        raise ValueError("Expected a local audio basename")
    path = (folder/filename).resolve()
    if path.parent != folder or not path.is_file():
        raise ValueError(f"Missing or invalid recording {filename}")
    return path


def audio_config(path):
    data = json.loads(path.read_text("utf-8-sig"))
    if not isinstance(data, dict) or set(data)-{"model", "voices", "effects"}:
        raise ValueError("Audio config accepts model, voices and effects only")
    model = data.get("model", "eleven_multilingual_v2")
    voices, effects = data.get("voices", {}), data.get("effects", {})
    if not isinstance(model,str) or model not in MODELS:
        raise ValueError("Unsupported speech model")
    if not isinstance(voices,dict) or not isinstance(effects,dict):
        raise ValueError("Expected voice and effect mappings")
    return model, {k.lower(): v for k,v in voices.items()}, effects


def effect_request(spec):
    if not isinstance(spec,dict) or set(spec)-{"prompt","seconds","gain","offset","file"}:
        raise ValueError("Invalid effect settings")
    text = spec.get("prompt")
    seconds = spec.get("seconds")
    if not isinstance(text,str) or not text.strip() or len(text)>450:
        raise ValueError("Use an effect prompt of 1 to 450 characters")
    if type(seconds) not in (int,float) or not .5 <= seconds <= 30:
        raise ValueError("Specify an effect duration from 0.5 to 30 seconds")
    gain, offset = spec.get("gain", .12), spec.get("offset", 0.)
    if type(gain) not in (int,float) or not 0 < gain <= 1:
        raise ValueError("Effect gain must be above zero and at most one")
    if type(offset) not in (int,float) or not -2 <= offset <= 2:
        raise ValueError("Use a cue offset within two seconds")
    return dict(text=text, duration_seconds=float(seconds), model_id="eleven_text_to_sound_v2")


def prepare(path, config, *, clips=None, generate=False, limit=None,
            mix_only=False, quality=None, width=None):
    """Compile and validate every asset before sending any requests."""
    if generate and (type(limit) is not int or limit < 0):
        raise ValueError("--generate requires a nonnegative --max-credits estimate limit")
    source = path.read_text("utf-8-sig")
    model, voices, effects = audio_config(config)
    draft = compile_script(source)
    used = {cue for _,cue in stage(draft).cues}
    folder = path.parent/"out"/path.stem/"eleven"
    cache = path.parent/"out"/"eleven-cache"
    folder.mkdir(parents=True, exist_ok=True)
    if clips is not None:
        clips = Path(clips).resolve(strict=True)
        if not clips.is_dir():
            raise ValueError("--clips must point to a directory")
    jobs, samples, entries = {}, {}, []

    def asset(label, filename, endpoint, payload, estimate):
        if clips is not None and filename:
            src = local_file(clips, filename)
            key = "local:"+src.name
            if key not in samples:
                samples[key] = decode(src)
            status = "local"
        else:
            request = json.dumps([endpoint,payload],sort_keys=True,ensure_ascii=False)
            key = sha256(request.encode()).hexdigest()
            src = cache/(key+".mp3")
            if key in jobs or key in samples:
                status = "shared"
            elif src.is_file():
                samples[key] = decode(src)
                status = "cached"
            else:
                jobs[key] = (endpoint, payload, src, estimate)
                status = "pending"
        entries.append(dict(label=label, asset=key, source=status,
                            estimate=estimate if status=="pending" else 0))
        return key

    speech, sounds = [], {}
    for b in draft.beats:
        if not b.text:
            continue
        voice = voices.get(b.speaker, "")
        if not (clips and b.clip) and (not isinstance(voice,str) or
                                       not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", voice)):
            raise ValueError(f"Provide a voice ID for {b.speaker} or reuse a named recording")
        if len(b.text) > 10000:
            raise ValueError("Split speech longer than 10,000 characters")
        speech.append(asset(f"line {len(speech)+1} / {b.speaker}", b.clip,
                            f"text-to-speech/{voice}", dict(text=b.text,model_id=model),
                            ceil(len(b.text)*MODELS[model])))
    for cue, spec in effects.items():
        payload = effect_request(spec)
        if cue in used:
            sounds[cue] = asset("effect / "+cue, spec.get("file"), "sound-generation",
                                payload, ceil(40*payload["duration_seconds"]))

    total = sum(job[3] for job in jobs.values())
    report = dict(model=model, estimated_new_credits=total, actual_credits=0,
                  assets=entries, requests=[], unused_effects=sorted(set(effects)-used))
    receipt = folder/"receipts"/f"{time_ns()}.json"

    def save():
        data = json.dumps(report,indent=2)+"\n"
        if report["requests"]:
            receipt.parent.mkdir(exist_ok=True)
            receipt.write_text(data, encoding="utf-8")
        (folder/"credits.json").write_text(data,encoding="utf-8")

    save()
    for entry in entries:
        print(f"{entry['label']}: {entry['source']} | estimate {entry['estimate']}")
    print(f"{len(jobs)} new requests | estimated {total} credits | {folder/'credits.json'}")
    if jobs and not generate:
        if quality or mix_only:
            raise ValueError("Missing audio. Supply local clips or review the estimate before generation")
        return report
    if generate and total > limit:
        raise ValueError("Estimate exceeds --max-credits. No requests sent")
    if jobs:
        cache.mkdir(parents=True, exist_ok=True)
        for _, _, path_out, _ in jobs.values():
            if path_out.with_suffix(".pending").exists():
                raise ValueError(f"Check prior request status for {path_out.stem} before retrying")
        from .voice import key as api_key
        if not api_key():
            raise ValueError("Set ELEVENLABS_API_KEY in the environment or local .env")
    spent = 0
    for key, (endpoint, payload, dest, estimate) in jobs.items():
        if spent+estimate > limit:
            raise ValueError("Reported charges leave insufficient budget for the next request")
        lock = dest.with_suffix(".pending")
        try:
            lock.touch(exist_ok=False)
        except FileExistsError:
            raise ValueError(f"Check prior request status before removing {lock}") from None
        if dest.exists():
            lock.unlink()
            raise ValueError("Cache changed during generation. Recheck the estimate")
        record = dict(asset=key, estimate=estimate, status="unconfirmed", credits=None)
        report["requests"].append(record)
        report["actual_credits"] = None
        save()
        # No automatic retries. Keep the marker after an ambiguous network failure.
        audio, cost, request_id = _api(endpoint+"?output_format=mp3_44100_128",payload,audio=True)
        try:
            credits = float(cost)
            if not isfinite(credits) or credits < 0:
                credits = None
        except (TypeError, ValueError):
            credits = None
        record.update(status="received",credits=credits,request_id=request_id)
        spent += estimate if credits is None else credits
        costs = [r["credits"] for r in report["requests"]]
        report["actual_credits"] = sum(costs) if None not in costs else None
        save()
        with TemporaryDirectory(dir=cache) as tmp:
            take = Path(tmp)/"take.mp3"
            take.write_bytes(audio)
            samples[key] = decode(take)
            take.replace(dest)
        lock.unlink()
        record["status"] = "saved"
        for entry in entries:
            if entry["asset"] == key and entry["source"] == "pending":
                entry["source"] = "generated"
        save()

    if mix_only or quality:
        plan = compile_script(source, recordings=[samples[k] for k in speech])
        for cue, key in sounds.items():
            spec = effects[cue]
            data = samples[key]
            plan.dialogue.effects[cue] = (data/np.max(np.abs(data)), spec.get("gain",.12),
                                          spec.get("offset",0.))
        scene = stage(plan)
        if mix_only:
            plan.write(folder,scene)
            mix(scene,plan.dialogue,scene.frames(),folder/"mix.wav")
        else:
            export_plan(plan,scene,folder/quality,quality,width)
    print("New reported credits:",report["actual_credits"] if report["actual_credits"] is not None else "unknown")
    return report
