# -*- coding: utf-8 -*-
import io, re, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
src = r'B:\02_GIT CONNECTED\wiki\articles\Templates\Template_Expressways of Okaiken.mediawiki'
t = io.open(src, encoding='utf-8', newline='').read()
print('CRLF count:', t.count('\r\n'), '| LF count:', t.count('\n'))

m = re.search(r'\| group6 = Fixed Links & Crossings\r?\n\| list6 =\r?\n(.*?)\r?\n\r?\n\| group7', t, re.S)
assert m, 'group6 block not found'
old_block = m.group(0)
print('old block lines:', m.group(1).strip().splitlines())

new_list = '''* [[Harujima-Naruto Strait Bridge]]
* [[Sanzu-Kochi Link Bridge]]
* [[Sanzu-Kochi Link Tunnel]]
* [[Tosa Kaikyo Bridge]]
* [[Suzuka Kaikyo Bridge]]
* [[Minatojima Tunnel]]
* [[Okami Bay Aqua-Line]]
* [[Shiogami Bridge System]]
* [[Harujima-Shiogami Link Bridges]]
* [[List of fixed links of Okaiken]]'''
nl = '\r\n' if '\r\n' in t else '\n'
new_block = '| group6 = Fixed Links & Crossings' + nl + '| list6 =' + nl + new_list + nl + nl + '| group7'
t = t.replace(old_block, new_block)
io.open(src, 'w', encoding='utf-8', newline='').write(t)
shutil.copyfile(src, r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Infrastructure\Template_Expressways_of_Okaiken.mediawiki')
print('navbox updated + synced')
