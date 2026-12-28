/**
 * The live map update (S4) runs Python 3.11 and the bench (S12) 3.12: a file that only the newer one can read passes every bench run and then stops the update's step,
 * as the roof edges' did on 2026-12-28. So every Python file the update can come to, by name in its workflow or its shell or by import from one of those, is read by
 * tools/py311.py. With an older python3 here the parser itself says it. node tools/py311.test.js
 */
import { readFileSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..'), T = 'scan/tools', text = (f) => readFileSync(join(root, f), 'utf8');
const yml = text('.github/workflows/scan-after-walk.yml');
const v = /python-version: '([\d.]+)'/.exec(yml)?.[1];
if (v !== '3.11') throw new Error(`S4 runs Python ${v} now, and this test holds its files to 3.11: set it to the new one`);
const named = (s) => [...s.matchAll(/scan\/tools\/([\w-]+\.(?:py|sh))/g)].map((m) => m[1]), seen = new Set(), todo = named(yml);
while (todo.length) {
  const f = todo.pop(); if (seen.has(f) || !existsSync(join(root, T, f))) continue; seen.add(f); const s = text(join(T, f));
  todo.push(...named(s)); if (!f.endsWith('.py')) continue;
  for (const m of s.matchAll(/^\s*(?:import|from)\s+([\w, ]+)/gm)) for (const n of m[1].split(/,| as \w+| import .*/)) if (/^\w+$/.test(n.trim())) todo.push(`${n.trim()}.py`);
}
const files = [...seen].filter((f) => f.endsWith('.py')).map((f) => join(T, f));
for (const must of ['eave_carry.py', 'edges.py', 'walk_graph.py', 'surfaces.py']) if (!seen.has(must)) throw new Error(`the update's own ${must} was not come to: this test has lost its way`);
const run = (args, input) => spawnSync('python3', ['-I', ...args], { cwd: root, input, encoding: 'utf8' });
if (run(['--version']).error) { console.log('py311: no python3 here, not asked'); process.exit(0); }
// (that it can tell: three faults and what is none)
const say = run(['-c', `import sys; sys.path.insert(0, 'tools'); import py311 as P
for bad in ('f"{f"a"}"', 'f"{d["a"]}"', "f'{chr(10).join(x[\\'a\\'])}'"): assert P.faults(bad), bad
for good in ('f"{f\\'a\\'}"', 'f"{d[\\'a\\']}{{}}"', '"a" + f"{1:>{2}}"', 'f"""{d["a"]}"""'): assert not P.faults(good), good`]);
if (say.status) throw new Error(`tools/py311.py does not tell them: ${say.stderr}`);
const r = run(['tools/py311.py', ...files]);
if (r.status) throw new Error(`Python 3.11 cannot read these, and the live update runs it:\n${r.stdout}${r.stderr}`);
console.log(`py311: ${files.length} Python files of the live update can be read by 3.11: ok`);
