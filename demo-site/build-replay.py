"""uv run --with pillow python build-replay.py (macOS, offline run archive)."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
import json, math, re, subprocess
from PIL import Image

root = Path(__file__).resolve().parent
assets = root / 'assets/replay'
archive = root.parent / '.arm-local'
agent = archive / 'agent/final-1'
cams = assets / 'cams'
cams.mkdir(exist_ok=True)
run = json.loads((assets / 'final-1.json').read_text())
timeline = json.loads((assets / 'final-1-narration.json').read_text())
stats = timeline['stats']

def sources(camera):
    paths = sorted(agent.glob('obs-*/002.jpg') if camera == 'wrist' else
                   (archive / 'timelapse/final-1' / camera).glob('*.jpg'))
    times = subprocess.check_output(['stat', '-f', '%Fm', *paths], text=True).splitlines()
    return sorted((float(t), p, int(p.parent.name[4:] if camera == 'wrist' else p.stem))
                  for t, p in zip(times, paths, strict=True))

def thumbnail(item):
    path, dest = item
    with Image.open(path) as im:
        im.resize((320, 240), Image.Resampling.LANCZOS).save(dest, quality=86)

over, side, wrist = map(sources, ['iphone', 'workspace', 'wrist'])
assert len(over) == run['timelapse']['frames'] and over == sorted(over, key=lambda row: row[1])
assert all(over[f['frame']-1][2] == f['file'] for f in run['frames'])
def nearest(rows, t):
    return min(rows, key=lambda row: abs(row[0]-t))[2]

timeline['frames'] = [[t, num, nearest(side,t), nearest(wrist,t)] for t, _, num in over]
for msg in timeline['messages']:
    msg['frame'] = nearest([(t, p, i+1) for i,(t,p,_) in enumerate(over)],
                           datetime.fromisoformat(msg['t']).timestamp())

events = [(t, f'rua observation · iphone wrist workspace', '') for t, _, _ in wrist]
jobs, contacts = [], []
for job in range(1, stats['jobs']+1):
    move = agent / f'move-{job}.json'
    requests = json.loads(move.read_text())['steps']
    result = json.loads((agent / f'result-{job}.json').read_text())
    steps = (result.get('result') or result['error']['record'])['steps']
    start = move.stat().st_mtime
    end = steps[-1][0]['record']['achieved']['sampled_at']
    assert start <= end and (not jobs or jobs[-1] <= end)
    jobs.append(end)
    for i,(request, step) in enumerate(zip(requests, steps, strict=True), 1):
        record = step[0]['record']
        achieved = record.get('achieved', {})
        # Only the last step normally has an encoder timestamp.
        t = achieved.get('sampled_at', start+(end-start)*i/len(steps))
        if record['label'] == 'set_gripper':
            grip = record['completion']['gripper']
            contact = grip['kind'] == 'stopped_short'
            if contact:
                contacts.append(t)
            call = 'set_gripper'
            status = f"{'contact' if contact else grip['kind']} {grip['measured_angle_degrees']:.1f}°"
        else:
            goal = request['arms']['arm']['goal']
            yaw = goal['orientation']['jaw_yaw_degrees']
            xyz = ', '.join(f'{x:g}' for x in goal['position_mm'])
            call = f'move_to_pose → [{xyz}] mm · yaw {yaw:g}°'
            err = achieved.get('joint_error_degrees')
            if err is None:
                err = math.degrees(float(re.search(r'([\d.]+) rad', record['completion']['detail'])[1]))
            status = f"{record['goal_status']} · err {err:.1f}°"
        events.append((t, f'rua job run #{job} · {record["label"]}', status, call))
assert len(contacts) == stats['grasps']
timeline.update(jobs=jobs, contacts=contacts, tools=sorted(events))
(assets / 'timeline.json').write_text(json.dumps(timeline, ensure_ascii=False, separators=(',',':')))
with ThreadPoolExecutor(6) as pool:
    list(pool.map(thumbnail, ((p, cams / f'{camera}-{num}.jpg')
        for camera, rows in [('iphone', over), ('workspace', side), ('wrist', wrist)]
        for _, p, num in rows)))
