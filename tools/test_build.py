"""Exercise the production build in an isolated temporary project."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import re

root = Path(__file__).resolve().parents[1]
base = 'https://test.invalid/mancherikalam-supermarket'
values = dict(SM_PHONE='9123456789', SM_STREET_ADDRESS='Test & Test <Road>',
              SM_PINCODE='123456', SM_MAPS_LINK='https://maps.app.goo.gl/test',
              SM_HOURS='09:00-18:00,'*6+'closed', SM_DEPARTMENTS='o|Test|പരീക്ഷണം')
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    for item in ['tools','assets']:
        shutil.copytree(root/item,folder/item)
    shutil.copyfile(root/'.nojekyll', folder/'.nojekyll')
    env = {k:v for k,v in os.environ.items() if not k.startswith('SM_')}

    def run(fields):
        return subprocess.run([sys.executable,'tools/build.py','--release','--base',base],
                              cwd=tmp,env={**env,**fields},capture_output=True)

    for key in values:
        assert run({**values,key:''}).returncode, key
    for key,value in [('SM_HOURS','bad'),('SM_MAPS_LINK','http://invalid'),('SM_PHONE','abc')]:
        assert run({**values,key:value}).returncode
    result = run(values)
    assert result.returncode==0, result.stderr
    out = folder/'_site'
    home = (out/'index.html').read_text(encoding='utf8')
    assert 'Test &amp; Test &lt;Road&gt;' in home and 'wa.me' not in home
    assert 'tel:+919123456789' in home and 'Closed' in home
    assert base+'/privacy.html' in (out/'sitemap.xml').read_text()
    assert 'href="/mancherikalam-supermarket/"' in (out/'404.html').read_text(encoding='utf8')
    assert not (out/'CNAME').exists()
    assert set((out/'assets/img').iterdir()) == {out/'assets/img/store'}
    assert len(list((out/'assets/img/store').iterdir())) == 13
    assert base+'/assets/img/store/logo.jpg' in home
    for photo in (root/'assets/img/store').iterdir():
        assert 'assets/img/store/'+photo.name in home
        assert (out/'assets/img/store'/photo.name).read_bytes() == photo.read_bytes()
    schema = json.loads(re.search(r'application/ld\+json">(.*?)</script>',home).group(1))
    assert schema['address']['streetAddress']==values['SM_STREET_ADDRESS']
    assert run({**values,'SM_WHATSAPP':values['SM_PHONE']}).returncode==0
    assert 'wa.me/919123456789' in (out/'index.html').read_text(encoding='utf8')
    print('Release tests passed')
