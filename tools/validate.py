import json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REQUIRED={'hypothesis':{'rq'},'experiment':{'hypothesis'},'result':{'experiment','code','data'},'claim':{'result'}}
def validate(nodes, root=ROOT):
    errors=[]; index={n['id']:n for n in nodes}
    if len(index)!=len(nodes): errors.append('Duplicate IDs')
    for n in nodes:
        ident=n['id']; deps=n.get('depends_on',[])
        for d in deps:
            if d not in index: errors.append(f'{ident}: missing dependency {d}')
        types={index[d]['type'] for d in deps if d in index}
        if not REQUIRED.get(n['type'],set()) <= types: errors.append(f'{ident}: missing required dependency types')
        if n.get('path'):
            p=(root/n['path']).resolve()
            if not p.is_relative_to(root.resolve()) or not p.is_file(): errors.append(f'{ident}: invalid artifact path')
            elif n.get('sha256') and hashlib.sha256(p.read_bytes()).hexdigest()!=n['sha256']: errors.append(f'{ident}: hash mismatch')
        elif n['type'] in {'code','data','result'}: errors.append(f'{ident}: missing artifact path')
    def visit(k, stack, done):
        if k in stack: return True
        if k in done or k not in index: return False
        if any(visit(d,stack|{k},done) for d in index[k].get('depends_on',[])): return True
        done.add(k); return False
    if any(visit(k,set(),set()) for k in index): errors.append('Dependency cycle')
    return errors
if __name__=='__main__':
    nodes=json.loads((ROOT/'research/evidence.json').read_text())['nodes']; errors=validate(nodes)
    print('\n'.join(errors) if errors else ('Structural checks passed' if nodes else 'No evidence yet; empty template'))
    raise SystemExit(bool(errors))
