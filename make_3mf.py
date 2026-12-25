"""Build and slice a Bambu Studio 3MF from STL files, one filament per plate.

Usage: python make_3mf.py job.json [folder for preview pictures]
       python make_3mf.py --printers             printers selected in Bambu Studio
       python make_3mf.py --profiles "<printer>" matching process and filament profiles
Job format: see README.en.md and example/job.json. Paths are relative to the job file.
Environment: BAMBU_STUDIO (program file), BAMBU_PROFILES (folder with machine, process, filament).
"""
import functools, html, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor

EXE = pathlib.Path(os.environ.get('BAMBU_STUDIO') or r'C:\Program Files\Bambu Studio\bambu-studio.exe')


def profile_dir():
    if os.environ.get('BAMBU_PROFILES'):
        return pathlib.Path(os.environ['BAMBU_PROFILES'])
    d = pathlib.Path(os.environ.get('APPDATA', '')) / 'BambuStudio/system/BBL'
    return d if d.is_dir() else EXE.parent / 'resources/profiles/BBL'


@functools.lru_cache
def load_all(root, kind):
    """Profiles by name: file names differ from the name when it contains a slash."""
    out = {}
    for f in sorted((root / kind).glob('*.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        out[d.get('name', f.stem)] = d
    return out


def flat(root, kind, name):
    """Resolve inherits and include: the command line only accepts complete profiles."""
    d = load_all(root, kind).get(name)
    if d is None:
        sys.exit(f'Profile not found in {root / kind}: {name}')
    out = flat(root, kind, d['inherits']) if d.get('inherits') else {}
    for i in d.get('include', []):
        t = load_all(root, kind)[i]
        out.update({k: v for k, v in t.items() if k not in ('name', 'type', 'from', 'instantiation', 'setting_id')})
    out.update(d)
    out.pop('include', None)
    out.update(inherits='')
    out['from'] = 'system'
    return out


def printers(conf, root):
    """Printers ticked in Bambu Studio's printer selection, one entry per nozzle size."""
    if not conf.is_file():
        sys.exit(f'Bambu Studio settings not found: {conf}')
    d, _ = json.JSONDecoder().raw_decode(conf.read_text(encoding='utf-8'))  # a checksum line follows the JSON
    names = [f"{m['model']} {n} nozzle" for m in d.get('models', []) if m.get('vendor') == 'BBL'
             for n in m.get('nozzle_diameter', '').replace('"', '').split(';') if n]
    return [n for n in names if n in load_all(root, 'machine') and len(flat(root, 'machine', n)['nozzle_diameter']) == 1]


def profiles(root, kind, printer):
    """Selectable profiles that name this printer as compatible."""
    return [n for n, d in load_all(root, kind).items() if d.get('instantiation') == 'true'
            and printer in flat(root, kind, n).get('compatible_printers', [])]


def plate_offset(i, n, width, depth):
    """Bambu Studio lays plates out in a grid with a gap of 20 % of the bed size."""
    cols = math.ceil(math.sqrt(n))
    return i % cols * width * 1.2, -(i // cols) * depth * 1.2


def studio(out, *args):
    out.mkdir(exist_ok=True)
    r = subprocess.run([str(EXE), '--outputdir', str(out), *map(str, args)], capture_output=True, timeout=900)
    f = out / 'result.json'
    res = json.loads(f.read_text(encoding='utf-8')) if f.is_file() else {}
    if r.returncode or res.get('return_code') != 0:
        sys.exit(f"Bambu Studio failed: {res.get('return_code', r.returncode)} {res.get('error_string', '')}")


def read(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def object_ids(config):
    return {n: i for i, n in re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]*)\.stl"/>', config)}


def transforms(path):
    d = read(path)
    config, model = d['Metadata/model_settings.config'].decode(), d['3D/3dmodel.model'].decode()
    if config.count('<plate>') != 1:
        sys.exit(f'{path.stem}: parts do not fit on one plate')
    t = dict(re.findall(r'<item objectid="(\d+)"[^>]*? transform="([^"]*)"', model))
    return {n: [float(x) for x in t[i].split()] for n, i in object_ids(config).items()}


def stage(job, base, work):
    """Copy every part under a unique name and return [{name: settings}, ...] per plate."""
    plates, seen = [], set()
    for p in job['plates']:
        parts = {}
        for part in p['parts']:
            src, count = base / part['file'], int(part.get('count', 1))
            if src.suffix.lower() != '.stl' or not src.is_file():
                sys.exit(f'Not an existing STL file: {src}')
            for k in range(count):
                name = part.get('name', src.stem) + (f'_{k + 1}' if count > 1 else '')
                if not re.fullmatch(r'[\w.-]+', name) or name in seen:
                    sys.exit(f'Part name must be unique and use only letters, digits, _ . -: {name}')
                seen.add(name)
                shutil.copy(src, work / f'{name}.stl')
                parts[name] = part.get('settings', {})
        if not parts:
            sys.exit(f"Plate {p['name']} has no parts")
        plates.append(parts)
    return plates


def main(job_file, preview=None):
    job_file = pathlib.Path(job_file).resolve()
    job, base, root = json.loads(job_file.read_text(encoding='utf-8')), job_file.parent, profile_dir()
    if not EXE.is_file():
        sys.exit(f'Bambu Studio not found: {EXE}. Set BAMBU_STUDIO.')
    output = base / job['output']
    machine, process = flat(root, 'machine', job['printer']), flat(root, 'process', job['process'])
    if len(machine['nozzle_diameter']) > 1:
        sys.exit('Printers with two nozzles are not supported')  # shortcut: flush data for one nozzle only, extend when needed
    process.update(job.get('settings', {}))
    area = [list(map(float, p.split('x'))) for p in machine['printable_area']]
    width, depth = (max(a) - min(a) for a in zip(*area))
    fils = list(dict.fromkeys((p['filament'], p.get('color', '#C0C0C0')) for p in job['plates']))

    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        plates = stage(job, base, work)
        for n, d in [('m', machine), ('p', process)] + [(f'f{i}', flat(root, 'filament', f)) for i, (f, _) in enumerate(fils)]:
            (work / f'{n}.json').write_text(json.dumps(d), encoding='utf-8')
        load = ['--curr-bed-type', job['bed'], '--load-settings', f"{work / 'm.json'};{work / 'p.json'}", '--load-filaments']
        stl = lambda names: [work / f'{n}.stl' for n in names]

        def arrange(i):
            f = work / f'f{fils.index((job["plates"][i]["filament"], job["plates"][i].get("color", "#C0C0C0")))}.json'
            studio(work / f'a{i}', *load, f, '--arrange', 1, '--export-3mf', 'a.3mf', *stl(plates[i]))
            return transforms(work / f'a{i}/a.3mf')

        with ThreadPoolExecutor(2) as pool:
            placed = list(pool.map(arrange, range(len(plates))))
        studio(work / 'base', *load, ';'.join(str(work / f'f{i}.json') for i in range(len(fils))),
               '--arrange', 0, '--export-3mf', 'b.3mf', *stl(n for p in plates for n in p))

        d = {n: b for n, b in read(work / 'base/b.3mf').items()
             if not re.match(r'Metadata/(.*\.png|filament_seq.*|slice_info.*)$', n)}
        model, config = d['3D/3dmodel.model'].decode(), d['Metadata/model_settings.config'].decode()
        ids = object_ids(config)
        plate_xml = ''
        for i, (p, parts) in enumerate(zip(job['plates'], plates)):
            dx, dy = plate_offset(i, len(plates), width, depth)
            fil = fils.index((p['filament'], p.get('color', '#C0C0C0'))) + 1
            for name, settings in parts.items():
                t = placed[i][name]
                t[9] += dx
                t[10] += dy
                model, a = re.subn(rf'(<item objectid="{ids[name]}"[^>]*? transform=")[^"]*',
                                   lambda m: m[1] + ' '.join(f'{x:.9g}' for x in t), model)
                extra = ''.join(f'\n    <metadata key="{html.escape(k)}" value="{html.escape(str(v))}"/>' for k, v in settings.items())
                config, b = re.subn(rf'(<object id="{ids[name]}">.*?)<metadata key="extruder" value="\d+"/>',
                                    lambda m: f'{m[1]}<metadata key="extruder" value="{fil}"/>{extra}', config, count=1, flags=re.S)
                if (a, b) != (1, 1):
                    sys.exit(f'{name}: unexpected 3MF structure, this Bambu Studio version may not be supported')
                config = config.replace(f'"{name}.stl"', f'"{name}"')
            plate_xml += (f'  <plate>\n    <metadata key="plater_id" value="{i + 1}"/>\n'
                          f'    <metadata key="plater_name" value="{html.escape(p["name"])}"/>\n'
                          '    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
                          + ''.join(f'    <model_instance>\n      <metadata key="object_id" value="{ids[n]}"/>\n      <metadata key="instance_id" value="0"/>\n'
                                    f'      <metadata key="identify_id" value="{100 + int(ids[n])}"/>\n    </model_instance>\n' for n in parts) + '  </plate>\n')
        config = re.sub(r'  <plate>.*</plate>\n', lambda _: plate_xml, config, flags=re.S)
        model = model.replace('<metadata name="Title"></metadata>', f'<metadata name="Title">{html.escape(job.get("title", ""))}</metadata>')

        s, n = json.loads(d['Metadata/project_settings.config']), len(fils)
        # these lists must match the number of filaments, otherwise slicing fails with -100
        s.update(curr_bed_type=job['bed'], filament_colour=[c for _, c in fils], filament_map=['1'] * n, enable_prime_tower='0',
                 flush_volumes_matrix=['0' if a == b else '140' for a in range(n) for b in range(n)], flush_volumes_vector=['140'] * 2 * n)
        s['different_settings_to_system'][0] = ';'.join(sorted(job.get('settings', {})))
        d['3D/3dmodel.model'], d['Metadata/model_settings.config'] = model.encode(), config.encode()
        d['Metadata/project_settings.config'] = json.dumps(s, indent=4, ensure_ascii=False).encode()
        d['_rels/.rels'] = re.sub(rb'\s*<Relationship [^>]*\.png"[^>]*/>', b'', d['_rels/.rels'])
        with zipfile.ZipFile(work / 'project.3mf', 'w', zipfile.ZIP_DEFLATED) as z:
            for name, b in d.items():
                z.writestr(name, b)

        studio(work / 'out', '--slice', 0, '--export-3mf', 'o.3mf', work / 'project.3mf')
        done = read(work / 'out/o.3mf')
        info = re.findall(r'<plate>.*?</plate>', done['Metadata/slice_info.config'].decode(), re.S)
        if len(info) != len(plates):
            sys.exit(f'Expected {len(plates)} plates, got {len(info)}')
        for i, (x, parts) in enumerate(zip(info, plates)):
            v = dict(re.findall(r'<metadata key="(\w+)" value="([^"]*)"', x))
            names = re.findall(r'<object identify_id="\d+" name="([^"]*)"', x)
            if sorted(names) != sorted(parts) or v['outside'] != 'false':
                sys.exit(f'Plate {i + 1}: wrong or misplaced parts: {names}')
            t = int(v['prediction'])
            print(f"Plate {i + 1} {job['plates'][i]['name']}: {len(names)} parts, {t // 3600} h {t % 3600 // 60} min, "
                  f"{v['weight']} g, supports: {'yes' if v['support_used'] == 'true' else 'no'}")
            for w in sorted(set(re.findall(r'<warning msg="([^"]*)"', x))):
                print('  Warning:', w)
            if preview:
                pathlib.Path(preview).mkdir(parents=True, exist_ok=True)
                for k in ('plate', 'top'):
                    (pathlib.Path(preview) / f'{k}_{i + 1}.png').write_bytes(done[f'Metadata/{k}_{i + 1}.png'])
        shutil.copy(work / 'out/o.3mf', output)
    print('OK', output)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args == ['--printers']:
        print('\n'.join(printers(pathlib.Path(os.environ.get('APPDATA', '')) / 'BambuStudio/BambuStudio.conf', profile_dir())))
    elif len(args) == 2 and args[0] == '--profiles':
        flat(profile_dir(), 'machine', args[1])
        for kind in ('process', 'filament'):
            print(f'{kind}:', *profiles(profile_dir(), kind, args[1]), sep='\n  ')
    elif len(args) in (1, 2) and not args[0].startswith('-'):
        main(*args)
    else:
        sys.exit(__doc__)
