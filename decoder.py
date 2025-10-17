import struct
from utils import samples_from_frames, extract_bits_from_samples
import wave

# ---------------- XOR decryption ----------------
def xor_bytes(data: bytes, password: str) -> bytes:
    if not password:
        return data
    key = password.encode('utf-8')
    return bytes([b ^ key[i % len(key)] for i, b in enumerate(data)])

# ---------------- Decode payload ----------------
def decode(wav_in, bits_per_sample=1, password=None, out_file=None, is_text=True, progress_callback=None):
    with wave.open(wav_in, 'rb') as wf:
        params = wf.getparams()
        frames = wf.readframes(params.nframes)

    samples = samples_from_frames(frames, params.sampwidth, params.nchannels)
    flat_samples = samples.flatten() if params.nchannels > 1 else samples

    # Extract header (32 bits)
    header_bits = extract_bits_from_samples(flat_samples, bits_per_sample, required_bits=32)
    header_bytes = bytearray()
    for i in range(0, 32, 8):
        byte = 0
        for b in header_bits[i:i+8]:
            byte = (byte << 1) | b
        header_bytes.append(byte)
    payload_len = struct.unpack('>I', header_bytes)[0]

    # Extract payload
    total_bits = payload_len * 8
    payload_bits = extract_bits_from_samples(flat_samples, bits_per_sample, required_bits=32 + total_bits)[32:]
    bytes_out = bytearray()
    for i in range(0, len(payload_bits), 8):
        byte = 0
        for b in payload_bits[i:i+8]:
            byte = (byte << 1) | b
        bytes_out.append(byte)
        if progress_callback:
            progress_callback(int(i / len(payload_bits) * 100))

    # Decrypt
    bytes_out = xor_bytes(bytes_out, password)

    # Write to file
    if out_file:
        if is_text:
            if not out_file.lower().endswith('.txt'):
                out_file += '.txt'
            with open(out_file, 'w', encoding='utf-8', errors='ignore') as f:
                f.write(bytes_out.decode('utf-8', errors='ignore'))
        else:
            if not out_file.lower().endswith('.bin'):
                out_file += '.bin'
            with open(out_file, 'wb') as f:
                f.write(bytes_out)

    if progress_callback:
        progress_callback(100)

    return bytes_out
