import hashlib
import zipfile
from pathlib import Path

ref = Path(r"F:\Dowload\PROJECT_PROPOSAL.docx")
final = Path(r"F:\IT-HelpDeskManagement\outputs\PROJECT_PROPOSAL_IT_HELPDESK.docx")


def inventory(path):
    with zipfile.ZipFile(path) as zf:
        return {name: hashlib.sha256(zf.read(name)).hexdigest() for name in zf.namelist()}


a = inventory(ref)
b = inventory(final)
print(f"REF_PARTS={len(a)} FINAL_PARTS={len(b)}")
print("ADDED=" + ",".join(sorted(set(b) - set(a))))
print("REMOVED=" + ",".join(sorted(set(a) - set(b))))
changed = sorted(name for name in set(a) & set(b) if a[name] != b[name])
print("CHANGED=" + ",".join(changed))
if set(a) != set(b):
    raise SystemExit("Package part set changed")
if changed != ["word/document.xml"]:
    raise SystemExit(f"Unexpected changed parts: {changed}")
print("PACKAGE_PRESERVATION=PASS")
