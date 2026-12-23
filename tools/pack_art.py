"""Bundles the pictures of worlds 4 to 10, drawn into pieces/ by render_worlds.py, into one file per world: game/packs/world4.json ...
Run from the project root after drawing: python3 tools/pack_art.py. One file each, because the page that shows the game may hold 512 files at most."""
import base64,json,re,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent; OUT=R/'game/packs'; OUT.mkdir(exist_ok=True)
SET=dict(flake=4,planet=5,glow=6,balloon=7,shield=8,reef=9,robot=10); packs={w:{} for w in SET.values()}
for f in sorted((R/'pieces').glob('*.webp')):
    n=f.stem; kind,num=re.fullmatch(r'(.*?)(\d*)',n).groups()
    w=SET[kind] if kind in SET else (int(num)-1)//12+1 if kind in('plant','bud') else int(re.search(r'-w?(\d+)$',n).group(1))
    packs[w][n]=base64.b64encode(f.read_bytes()).decode()
for w,p in packs.items():
    (OUT/f'world{w}.json').write_text('{\n'+',\n'.join(f'{json.dumps(k)}:{json.dumps(v)}' for k,v in p.items())+'\n}\n'); print(w,len(p),(OUT/f'world{w}.json').stat().st_size//1024,'KB')
shutil.copy(R/'pieces/plug-8.webp',R/'game/art/plug-8.webp')   # used by the style sheet
