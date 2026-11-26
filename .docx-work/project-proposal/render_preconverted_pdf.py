import importlib.util
import sys
from pathlib import Path

RENDERER = Path(r"C:\Users\ACER\.codex\plugins\cache\openai-primary-runtime\documents\26.904.11930\skills\documents\render_docx.py")
PDF = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()

spec = importlib.util.spec_from_file_location("render_docx", RENDERER)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)

# The bundled runtime has no LibreOffice binary on this host. Word already
# produced the PDF, so keep the skill renderer's PDF-to-PNG path unchanged.
module.convert_to_pdf = lambda doc_path, user_profile, convert_tmp_dir, stem, verbose: (str(PDF), "")
paths = module.rasterize(str(PDF), str(OUT), dpi=150, verbose=False, emit_pdf=False)
for path in paths:
    print(path)
