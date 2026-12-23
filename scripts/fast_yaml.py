"""Speed for scripts/verify.sh only (row 523): the checks stay exactly as they are; only reading YAML gets faster.

verify.sh copies this file as sitecustomize.py into a fresh folder of its own run (MOVERA_VERIFY_CACHE, removed at the
end) and puts that folder on PYTHONPATH. Then yaml.safe_load(...) in every check of that run:
  * keys the text it is given by its SHA-256, so a changed file is never read from the cache;
  * the first time a text is seen in the run, parses it with the same yaml.safe_load as before;
  * keeps that result as a pickle in the run's folder; later loads of the same text unpickle it (a fresh copy each time,
    so a check that changes what it read changes only its own copy).
Without MOVERA_VERIFY_CACHE nothing is changed.
"""
import hashlib
import importlib.util
import os
import pickle
import sys

# This file hides any other sitecustomize.py on the path (some Python builds ship one): run that one first, unchanged.
_here = os.path.dirname(os.path.abspath(__file__))
for _entry in sys.path:
    _other = os.path.join(_entry or os.getcwd(), "sitecustomize.py")
    if os.path.abspath(os.path.dirname(_other)) != _here and os.path.isfile(_other):
        _spec = importlib.util.spec_from_file_location("_movera_next_sitecustomize", _other)
        _spec.loader.exec_module(importlib.util.module_from_spec(_spec))
        break

_DIR = os.environ.get("MOVERA_VERIFY_CACHE")
if _DIR:
    import yaml

    _pure = yaml.safe_load

    def _text(stream):
        if isinstance(stream, (str, bytes)):
            return stream
        return stream.read()

    def safe_load(stream):
        text = _text(stream)
        raw = text.encode("utf-8") if isinstance(text, str) else text
        path = os.path.join(_DIR, hashlib.sha256(raw).hexdigest() + ".pickle")
        try:
            with open(path, "rb") as f:
                return pickle.load(f)
        except FileNotFoundError:
            pass
        value = _pure(text)
        tmp = path + ".%d.tmp" % os.getpid()
        with open(tmp, "wb") as f:
            pickle.dump(value, f, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, path)
        return value

    yaml.safe_load = safe_load
