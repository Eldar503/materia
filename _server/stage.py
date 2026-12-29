"""Assemble public files next to this folder from a GitHub checkout."""
from pathlib import Path
import shutil
base=Path(__file__).resolve().parents[1]
target=base/'site'
if not (base/'index.html').is_file():raise SystemExit('Run from a checkout of the Pages branch.')
target.mkdir(exist_ok=True)
for f in ('index.html','404.html','privacy.html','contacts.html','tour.html','thanks.html','item.html','project.html','app.js','config.js','content.json','style.css','quote.js','quote.css','sitemap.xml'):
    shutil.copy2(base/f,target/f)
for d in ('api','assets','catalog','projects','kk','en'):
    shutil.copytree(base/d,target/d,dirs_exist_ok=True)
