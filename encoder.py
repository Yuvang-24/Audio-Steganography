import struct
from utils import samples_from_frames, frames_from_samples
import wave
import numpy as np

# ---------------- XOR encryption ----------------
def xor_bytes(data: bytes, password: str) -> bytes:
    if not password:
        return data
    key = password.encode('utf-8')
    return bytes([b ^ key[i % len(key)] for i, b in enumerate(data)])

# ---------------- Estimate capacity ----------------
def estimate_capacity(wav_file, bits_per_sample=1):
    with wave.open(wav_file, 'rb') as wf:
        nframes = wf.getnframes()
        nchannels = wf.getnchannels()
        return nframes * nchannels * bits_per_sample

# ---------------- Embed payload ----------------
def embed_payload(wav_in, wav_out, payload, bits_per_sample=1, encrypt_password=None, progress_callback=None):
    # Encrypt payload
    payload = xor_bytes(payload, encrypt_password)

    # 4-byte header for payload length
    payload_len = len(payload)
    payload = struct.pack('>I', payload_len) + payload

    with wave.open(wav_in, 'rb') as wf:
        params = wf.getparams()
        frames = wf.readframes(params.nframes)

    samples = samples_from_frames(frames, params.sampwidth, params.nchannels)
    flat_samples = samples.flatten() if params.nchannels > 1 else samples

    # Convert payload to bits
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    mask = (1 << bits_per_sample) - 1
    total_samples = len(flat_samples)
    for i, s in enumerate(flat_samples):
        if i * bits_per_sample >= len(bits):
            break
        value = 0
        for j in range(bits_per_sample):
            if i * bits_per_sample + j < len(bits):
                value = (value << 1) | bits[i * bits_per_sample + j]
        flat_samples[i] = (s & (~mask)) | value

        if progress_callback:
            progress_callback(int(i / total_samples * 100))

    if params.nchannels > 1:
        samples = flat_samples.reshape(-1, params.nchannels)
    else:
        samples = flat_samples

    new_frames = frames_from_samples(samples, params.sampwidth)
    with wave.open(wav_out, 'wb') as wf:
        wf.setparams(params)
        wf.writeframes(new_frames)

    if progress_callback:
        progress_callback(100)
