# Focused static safeguards for the text-only EVERMORE Family Story Studio.
from pathlib import Path
import re
p=Path("evermore-family-story-studio.html")
s=p.read_text()
checks={
 "six feature names": all(x in s for x in ["Family Tree","Life Story Timeline","Letters to Loved Ones","Memory Cinema","Memory Garden","Family Story Interviews"]),
 "private account sign-in": "signInWithPassword" in s and "auth.uid" not in s,
 "owner-scoped family tree query": "evermore_family_tree_people" in s and "owner_id:user.id" in s,
 "existing written memory types": all(x in s for x in ["'letter'","'tribute'","'family_interview'"]),
 "no media upload controls": not re.search(r'type="file"',s,re.I),
 "privacy boundary disclosed": "voice recreation" in s and "media uploads" in s,
}
for label,ok in checks.items():
 print(("PASS" if ok else "FAIL")+": "+label)
if not all(checks.values()): raise SystemExit(1)
