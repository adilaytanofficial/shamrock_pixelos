import os, re, sys, glob, shutil
dec, ov = sys.argv[1], sys.argv[2]
def edit(path, fn):
    s = open(path, encoding='utf-8').read(); n = fn(s)
    assert n != s, path
    open(path, 'w', encoding='utf-8').write(n)
y = dec + '/apktool.yml'
edit(y, lambda s: re.sub(r'renameManifestPackage: .*', 'renameManifestPackage: com.shamrock.camera', s))
edit(y, lambda s: re.sub(r"versionCode: .*", "versionCode: '1'", s))
edit(y, lambda s: re.sub(r"versionName: .*", "versionName: 1.0.0", s))
edit(dec + '/AndroidManifest.xml', lambda s: s.replace('authorities="com.google.android.apps.cameralite.', 'authorities="com.shamrock.camera.'))
for f in glob.glob(ov + '/CameraGoIconOverlay/res/mipmap-*/ic_launcher_foreground.png'):
    shutil.copy(f, dec + '/res/' + os.path.basename(os.path.dirname(f)) + '/')
done = 0
for f in glob.glob(dec + '/res/values*/strings.xml'):
    q = os.path.basename(os.path.dirname(f))
    src = ov + '/CameraGoLabelOverlay/res/' + q + '/strings.xml'
    if not os.path.exists(src):
        src = ov + '/CameraGoLabelOverlay/res/values/strings.xml' if q == 'values' else None
    s = open(f, encoding='utf-8').read()
    if src and 'name="app_name">' in s:
        label = re.search(r'name="app_name">([^<]*)<', open(src, encoding='utf-8').read()).group(1)
        s = re.sub(r'(name="app_name">)[^<]*<', lambda m: m.group(1) + label + '<', s)
        open(f, 'w', encoding='utf-8').write(s); done += 1
print('labels', done)
# aapt2 rejects resource names starting with '$' (inline animated-vector parts)
n = 0
for f in glob.glob(dec + '/res/**/*.xml', recursive=True):
    s = open(f, encoding='utf-8').read()
    t = re.sub(r'(?<=[/"])\$(?=[a-z_]+)', 'x_', s)
    if t != s:
        open(f, 'w', encoding='utf-8').write(t)
for f in glob.glob(dec + '/res/*/$*'):
    os.rename(f, os.path.join(os.path.dirname(f), 'x_' + os.path.basename(f)[1:])); n += 1
print('renamed', n)
