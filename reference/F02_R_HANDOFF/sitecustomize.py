import glob
_original = glob.glob
def windows_glob(pattern, *args, **kwargs):
    paths = _original(pattern, *args, **kwargs)
    if isinstance(pattern, str) and pattern.replace(chr(92), "/").endswith("/stage_*/test_class.csv.zip"):
        return [p.replace(chr(92), "/") for p in paths]
    return paths
glob.glob = windows_glob
