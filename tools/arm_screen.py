"""Read the six servos. Publish a local snapshot for robot.html, never a motion."""
import json
import os
from pathlib import Path
import sys
import math
import urllib.request
import uuid
import time
from arm_check import read, Serial, comports, subprocess

folder = Path(__file__).resolve().parents[1] / '.arm-local'
serial = (folder / 'controller-serial').read_text().strip()
if not serial.isalnum():
    raise SystemExit("Check .arm-local/controller-serial")
keys = ['shoulder_pan','shoulder_lift','elbow_flex','wrist_flex','wrist_roll','gripper']


def publish(data):
    temp = folder / f'{os.getpid()}.tmp'
    temp.write_text('window.armSample=' + json.dumps(data).replace('<', r'\u003c') + ';\n')
    temp.replace(folder / 'readings.js')


def sample():
    data = json.loads((folder / f'robots/so_follower/so101_{serial}.json').read_text())
    ports = [p.device for p in comports() if p.serial_number == serial]
    if ports != [f'/dev/cu.usbmodem{serial}1']:
        raise SystemExit('Expected the original arm on its USB port.')
    port = ports[0]
    if subprocess.run(['lsof','-t',port,port.replace('/cu.', '/tty.')],capture_output=True).stdout:
        raise SystemExit('USB busy. Stop the other arm program first.')
    rows = []
    with Serial(port, 1_000_000, timeout=.2, exclusive=True) as bus:
        for i,key in enumerate(keys,1):
            def reg(a,n=1):
                return read(bus,i,a,n)
            raw = reg(31,2)
            offset = -(raw & 2047) if raw & 2048 else raw
            low, high = reg(9,2), reg(11,2)
            expected = data[key]
            match = [i,offset,low,high] == [expected[k] for k in ('id','homing_offset','range_min','range_max')]
            rows.append(dict(id=i,match=match,low=low,high=high,offset=offset,
                             torque=reg(40),pos=reg(56,2),volts=reg(62)/10,
                             pid=[reg(21),reg(23),reg(22)],delay=reg(7),mode=reg(33),
                             lock=reg(55),acceleration=reg(85),limit=reg(16,2),current=reg(28,2)))
    return dict(time=int(time.time()*1000),serial=serial, robot="jibnip",rows=rows)



def follow():
    # Only query the local RUA server. Never reopen a port owned by RUA.
    try:
        from paper import observe
    except ImportError:
        observe = None
    base = 'http://127.0.0.1:8792/v1/robots'
    def get(path):
        with urllib.request.urlopen(base + path, timeout=1) as response:
            return json.load(response)
    robot = None
    while True:
        try:
            if not robot:
                only, = get('')
                robot = str(uuid.UUID(only['id']))
            state = get('/' + robot + '/state')
            arm, = state['arms']
            if state['robot'] != 'jibnip' or arm['arm'] != 'arm':
                raise ValueError('Another robot is selected.')
            angles = arm['measured_joints']
            if len(angles) != 5 or arm['gripper_opening'] is None or arm['fault'] or not arm['sampled_unix_nano']:
                raise ValueError(arm['fault'] or 'Waiting for feedback')
            try:
                media = get('/' + robot + '/media/status')
                camera = media['cameras'].get('wrist', {}).get('state', 'not configured')
            except (OSError, ValueError, KeyError, TypeError):
                camera = 'status unavailable'
            paper = None
            if observe:
                for source in ('workspace', 'iphone'):
                    candidate = observe(base + '/' + robot + '/cameras/' + source)
                    if candidate is None:
                        continue
                    candidate['source'] = source
                    if paper is None or candidate['ready'] or len(candidate['corners']) > len(paper['corners']):
                        paper = candidate
                    if paper['ready']:
                        break
            publish(dict(paper=paper,camera=camera, time=int(arm['sampled_unix_nano'])//1_000_000,
                         mode=arm['mode'], serial=serial, robot="jibnip",
                         openingPercent=round(100*arm['gripper_opening'],2),
                         degrees=[round(math.degrees(x),1) for x in angles]))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            robot = None
            publish(dict(error=str(exc)))
        time.sleep(1)


if __name__ == '__main__':
    os.umask(0o077)
    if sys.argv[1:] == ['--follow']:
        follow()
    else:
        result = sample()
        if any(not row['match'] or row['torque'] or row['mode'] for row in result['rows']):
            raise SystemExit('Check calibration, position mode and torque before starting.')
        if '--verify' not in sys.argv:
            print(json.dumps(result, indent=2))
