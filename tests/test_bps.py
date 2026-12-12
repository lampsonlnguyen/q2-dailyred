"""Synthetic BPS/ZIP round-trip across Python and JavaScript, no ROM needed."""
import importlib.util
import pathlib
import subprocess
import tempfile
import zipfile
import random

root = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bps", root/"scripts/generate-bps.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
with tempfile.TemporaryDirectory() as temp:
    d = pathlib.Path(temp)
    rng = random.Random(42)
    source = rng.randbytes(8192)
    target = source[:1000]+b"changes"*100+source[4096:7000]+source[1000:2000]
    (d/"source").write_bytes(source)
    (d/"target").write_bytes(target)
    (d/"patch").write_bytes(module.make_patch(source,target))
    with zipfile.ZipFile(d/"app.zip","w") as z:
        for name in ("q2app","run","q2-dailyred","title-menu.rgb565"):
            z.writestr(".dailyred/"+name,b"test")
    script = """import fs from 'node:fs';import assert from 'node:assert/strict';
import {applyBPS,addGameToZip} from '""" + (root/"docs/bps.mjs").as_uri() + """';
const d=process.argv[1],read=n=>new Uint8Array(fs.readFileSync(d+'/'+n));
const source=read('source'),patch=read('patch'),out=applyBPS(source,patch);
assert.deepEqual(out,read('target'));
const bad=patch.slice();bad[4]^=1;assert.throws(()=>applyBPS(source,bad));
const wrong=source.slice();wrong[0]^=1;assert.throws(()=>applyBPS(wrong,patch));
const zip=addGameToZip(read('app.zip'),out);
fs.writeFileSync(d+'/result.zip',new Uint8Array(await zip.arrayBuffer()));
assert.throws(()=>addGameToZip(read('result.zip'),out));"""
    subprocess.run(["node","--input-type=module","-e",script,str(d)],check=True)
    with zipfile.ZipFile(d/"result.zip") as z:
        assert z.testzip() is None
        assert z.read(".dailyred/dailyred")==target
        assert z.read(".dailyred/run")==b"test"
print("BPS and ZIP round-trip passed.")
