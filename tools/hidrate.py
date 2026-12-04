#!/usr/bin/env python3
"""macOS only: count input reports from a HID device (default: DS4 054c:05c4) with IOKit, no third-party modules.

  python3 -I tools/hidrate.py [seconds] [vid] [pid] [--wait-move]

Connect the controller to the Mac in DS4 mode (blue) first. macOS may ask for Input Monitoring permission for the
terminal. Prints the open result, then per-second report counts and a summary: report intervals from the kernel's
timestamps, how often the stick bytes changed, and the DS4 timestamp/counter fields. --wait-move starts measuring
when a stick moves (move it for the whole run). The raw rows go to hidrate_rows.txt in the current folder.
"""
import ctypes as C
import sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
secs = float(args[0]) if args else 10
VID = int(args[1], 16) if len(args) > 1 else 0x054C
PID = int(args[2], 16) if len(args) > 2 else 0x05C4

IOKit = C.CDLL('/System/Library/Frameworks/IOKit.framework/IOKit')
CF = C.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
libc = C.CDLL('/usr/lib/libSystem.dylib')
vp = C.c_void_p

for name, res, args in [
    ('IOHIDManagerCreate', vp, [vp, C.c_uint32]),
    ('IOHIDManagerSetDeviceMatching', None, [vp, vp]),
    ('IOHIDManagerCopyDevices', vp, [vp]),
    ('IOHIDDeviceOpen', C.c_int32, [vp, C.c_uint32]),
    ('IOHIDDeviceClose', C.c_int32, [vp, C.c_uint32]),
    ('IOHIDDeviceScheduleWithRunLoop', None, [vp, vp, vp]),
    ('IOHIDDeviceGetProperty', vp, [vp, vp]),
    ('IOHIDDeviceGetReport', C.c_int32, [vp, C.c_int, C.c_long, C.POINTER(C.c_uint8), C.POINTER(C.c_long)]),
]:
    f = getattr(IOKit, name); f.restype = res; f.argtypes = args
CB = C.CFUNCTYPE(None, vp, C.c_int32, vp, C.c_int, C.c_uint32, C.POINTER(C.c_uint8), C.c_long, C.c_uint64)
IOKit.IOHIDDeviceRegisterInputReportWithTimeStampCallback.restype = None
IOKit.IOHIDDeviceRegisterInputReportWithTimeStampCallback.argtypes = [vp, C.POINTER(C.c_uint8), C.c_long, CB, vp]
for name, res, args in [
    ('CFDictionaryCreateMutable', vp, [vp, C.c_long, vp, vp]),
    ('CFDictionarySetValue', None, [vp, vp, vp]),
    ('CFNumberCreate', vp, [vp, C.c_int, vp]),
    ('CFNumberGetValue', C.c_bool, [vp, C.c_int, vp]),
    ('CFStringCreateWithCString', vp, [vp, C.c_char_p, C.c_uint32]),
    ('CFStringGetCString', C.c_bool, [vp, C.c_char_p, C.c_long, C.c_uint32]),
    ('CFSetGetCount', C.c_long, [vp]),
    ('CFGetTypeID', C.c_ulong, [vp]),
    ('CFStringGetTypeID', C.c_ulong, []),
    ('CFSetGetValues', None, [vp, C.POINTER(vp)]),
    ('CFRunLoopGetCurrent', vp, []),
    ('CFRunLoopRunInMode', C.c_int32, [vp, C.c_double, C.c_bool]),
]:
    f = getattr(CF, name); f.restype = res; f.argtypes = args

class TB(C.Structure):
    _fields_ = [('numer', C.c_uint32), ('denom', C.c_uint32)]
tb = TB(); libc.mach_timebase_info(C.byref(tb))
TICK_NS = tb.numer / tb.denom

def cfstr(s): return CF.CFStringCreateWithCString(None, s.encode(), 0x08000100)
def cfnum(n):
    v = C.c_int32(n); return CF.CFNumberCreate(None, 3, C.byref(v))
def prop_str(dev, key):
    r = IOKit.IOHIDDeviceGetProperty(dev, cfstr(key))
    if not r: return None
    if CF.CFGetTypeID(r) == CF.CFStringGetTypeID():
        buf = C.create_string_buffer(256)
        return buf.value.decode(errors='replace') if CF.CFStringGetCString(r, buf, 256, 0x08000100) else '?'
    v = C.c_int64()
    return v.value if CF.CFNumberGetValue(r, 4, C.byref(v)) else '?'

kDictKeyCB = vp.in_dll(CF, 'kCFTypeDictionaryKeyCallBacks')
kDictValCB = vp.in_dll(CF, 'kCFTypeDictionaryValueCallBacks')
mode = vp.in_dll(CF, 'kCFRunLoopDefaultMode')

mgr = IOKit.IOHIDManagerCreate(None, 0)
match = CF.CFDictionaryCreateMutable(None, 0, C.addressof(kDictKeyCB), C.addressof(kDictValCB))
CF.CFDictionarySetValue(match, cfstr('VendorID'), cfnum(VID))
CF.CFDictionarySetValue(match, cfstr('ProductID'), cfnum(PID))
IOKit.IOHIDManagerSetDeviceMatching(mgr, match)
devs = IOKit.IOHIDManagerCopyDevices(mgr)
n = CF.CFSetGetCount(devs) if devs else 0
if not n:
    sys.exit(f'No HID device {VID:04x}:{PID:04x} found.')
arr = (vp * n)(); CF.CFSetGetValues(devs, arr)
for d in arr:
    print('device:', prop_str(d, 'Product'), '| transport', prop_str(d, 'Transport'),
          '| usage', prop_str(d, 'PrimaryUsagePage'), prop_str(d, 'PrimaryUsage'),
          '| max input report', prop_str(d, 'MaxInputReportSize'))
dev = arr[0]
rc = IOKit.IOHIDDeviceOpen(dev, 0) & 0xffffffff
names = {0: 'OK', 0xe00002c5: 'kIOReturnExclusiveAccess (another process holds it)',
         0xe00002e2: 'kIOReturnNotPermitted (macOS privacy: Input Monitoring)', 0xe00002bc: 'kIOReturnError'}
print(f'IOHIDDeviceOpen: 0x{rc:08x} {names.get(rc, "")}')
if rc:
    sys.exit(1)

rows = []   # (kernel ns, report id, sticks tuple, ds4 ts, counter)
first = []

def on_report(ctx, result, sender, rtype, rid, rep, length, ts):
    b = bytes(rep[:length])
    # buffer includes the report ID byte for numbered reports
    if b and b[0] == rid: b = b[1:]
    o = 2 if rid == 0x11 else 0
    sticks = b[o:o + 4] if len(b) >= o + 4 else b[:4]
    dts = int.from_bytes(b[o + 9:o + 11], 'little') if len(b) >= o + 11 else None
    cnt = b[o + 6] >> 2 if len(b) > o + 6 else None
    rows.append((ts * TICK_NS, rid, sticks, dts, cnt))
    if len(first) < 2: first.append((rid, b[:24].hex(' ')))

cb = CB(on_report)
buf = (C.c_uint8 * 1024)()
IOKit.IOHIDDeviceRegisterInputReportWithTimeStampCallback(dev, buf, 1024, cb, None)
IOKit.IOHIDDeviceScheduleWithRunLoop(dev, CF.CFRunLoopGetCurrent(), mode)

CF.CFRunLoopRunInMode(mode, 1.0, False)
if not any(r[1] == 0x11 for r in rows):
    fb = (C.c_uint8 * 64)(); ln = C.c_long(64)
    r = IOKit.IOHIDDeviceGetReport(dev, 2, 0x02, fb, C.byref(ln)) & 0xffffffff
    print(f'no 0x11 reports in 1 s ({len(rows)} other); feature 0x02 read: 0x{r:08x}, {ln.value} bytes')
rows.clear()
if '--wait-move' in sys.argv:
    print('waiting for stick movement (up to 300 s)...', flush=True)
    waited = 0
    while waited < 300:
        CF.CFRunLoopRunInMode(mode, 0.1, False)
        waited += 0.1
        if any(max(abs(x - 0x80) for x in r[2]) > 20 for r in rows[-50:]):
            break
        del rows[:-200]
    print(f'movement after {waited:.1f} s', flush=True)
    rows.clear()
t_end = secs
while t_end > 0:
    step = min(1.0, t_end)
    k0 = len(rows)
    CF.CFRunLoopRunInMode(mode, step, False)
    t_end -= step
    seg = rows[k0:]
    chg = sum(1 for i in range(1, len(seg)) if seg[i][2] != seg[i - 1][2])
    gap = max(((seg[i][0] - seg[i - 1][0]) / 1e6 for i in range(1, len(seg))), default=0)
    print(f'  {len(seg):4d} reports, stick changed {chg:4d} times, longest gap {gap:5.1f} ms', flush=True)
IOKit.IOHIDDeviceClose(dev, 0)

for rid, h in first: print(f'report 0x{rid:02x}: {h}')
if len(rows) < 3: sys.exit('too few reports')
span = (rows[-1][0] - rows[0][0]) / 1e9
iv = sorted((rows[i][0] - rows[i - 1][0]) / 1e6 for i in range(1, len(rows)))
ch = sum(1 for i in range(1, len(rows)) if rows[i][2] != rows[i - 1][2])
dts = sorted(((rows[i][3] - rows[i - 1][3]) & 0xffff) * 16 / 3 / 1000 for i in range(1, len(rows)) if rows[i][3] is not None and rows[i - 1][3] is not None)
st = sorted((rows[i][4] - rows[i - 1][4]) & 63 for i in range(1, len(rows)) if rows[i][4] is not None and rows[i - 1][4] is not None)
P = lambda a, p: a[min(len(a) - 1, int(p * (len(a) - 1) + .5))] if a else float('nan')
print(f'reports: {len(rows)} in {span:.2f} s = {(len(rows) - 1) / span:.1f}/s; ids {sorted(set(r[1] for r in rows))}')
print(f'interval ms: min {iv[0]:.2f}  median {P(iv, .5):.2f}  p95 {P(iv, .95):.2f}  p99 {P(iv, .99):.2f}  max {iv[-1]:.2f}')
hist = {}
for x in iv: hist[min(int(x), 40)] = hist.get(min(int(x), 40), 0) + 1
print('interval histogram (ms: count):', ', '.join(f'{k}:{v}' for k, v in sorted(hist.items())))
print(f'stick bytes changed: {ch} times = {ch / span:.1f}/s')
if dts: print(f'DS4 timestamp delta ms: median {P(dts, .5):.2f}  p95 {P(dts, .95):.2f}  (min {dts[0]:.2f} max {dts[-1]:.2f})')
if st: print(f'DS4 counter step: median {P(st, .5)}  values {sorted(set(st))[:10]}')
with open('hidrate_rows.txt', 'w') as f:
    for t, rid, sticks, dts, cnt in rows:
        f.write(f'{(t - rows[0][0]) / 1e6:.3f} {sticks.hex()} {dts} {cnt}\n')
