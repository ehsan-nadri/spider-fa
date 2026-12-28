"""Install the pinned Persian model into the local, ignored models directory."""
from hashlib import sha256
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.request import urlopen
import zipfile

NAME = "vosk-model-small-fa-0.42"
URL = f"https://alphacephei.com/vosk/models/{NAME}.zip"
SHA = "977cb5faa538f3a835ccfd35f5f6d8284b5c450b89c700b9bd4736b66536ad46"
root = Path(__file__).resolve().parents[1] / "models"
root.mkdir(exist_ok=True)
if (root / NAME).exists():
    sys.exit("Model directory already exists. Refusing to overwrite it.")
with tempfile.TemporaryDirectory(dir=root) as temp:
    archive = Path(temp) / "model.zip"
    if len(sys.argv) == 2:
        archive = Path(sys.argv[1])
    else:
        with urlopen(URL, timeout=90) as response, archive.open("wb") as file:
            shutil.copyfileobj(response, file)
    if sha256(archive.read_bytes()).hexdigest() != SHA:
        sys.exit("Unexpected archive checksum")
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            if not name.startswith(NAME + "/test/"):
                z.extract(name, temp)
    model = Path(temp) / NAME
    (model / "uuid").write_text(SHA, encoding="ascii")
    model.rename(root / NAME)
print("Installed", NAME)
