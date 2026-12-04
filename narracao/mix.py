import re, numpy as np
from kokoro_onnx import Kokoro
K = Kokoro('modelos/kokoro-v1.0.onnx', 'modelos/voices-v1.0.bin')

def phon(text):
    """text with English parts in {braces}"""
    out = []
    for part in re.split(r'(\{[^}]*\}|\[\[[^\]]*\]\])', text):
        if not part.strip(): continue
        if part.startswith('[['):
            out.append(part[2:-2])
        elif part.startswith('{'):
            out.append(K.tokenizer.phonemize(part[1:-1], 'en-us'))
        else:
            out.append(K.tokenizer.phonemize(part, 'pt-br'))
    return ' '.join(o.strip() for o in out)

def say(text, speed=1.0, voice='pf_dora'):
    p = phon(text)
    s, sr = K.create(p, voice=voice, speed=speed, lang='pt-br', is_phonemes=True)
    return s, sr
