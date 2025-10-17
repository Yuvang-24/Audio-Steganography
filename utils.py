import wave
import numpy as np

# ---------------- Samples ↔ Frames ----------------
def samples_from_frames(frames, sampwidth, nchannels):
    """Convert byte frames to numpy array of samples"""
    if sampwidth == 1:
        dtype = np.uint8
    elif sampwidth == 2:
        dtype = np.int16
    else:
        raise ValueError("Unsupported sample width")
    samples = np.frombuffer(frames, dtype=dtype)
    if nchannels > 1:
        samples = samples.reshape(-1, nchannels)
    return samples

def frames_from_samples(samples, sampwidth):
    """Convert numpy array of samples to byte frames"""
    return samples.astype({1: np.uint8, 2: np.int16}[sampwidth]).tobytes()

# ---------------- Extract bits from samples ----------------
def extract_bits_from_samples(samples, bits_per_sample, required_bits):
    flat_samples = samples.flatten() if samples.ndim > 1 else samples
    bits = []
    mask = (1 << bits_per_sample) - 1
    for s in flat_samples:
        for i in reversed(range(bits_per_sample)):
            bits.append((s >> i) & 1)
            if len(bits) >= required_bits:
                return bits
    return bits
