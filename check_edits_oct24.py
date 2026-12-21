import sys
sys.stdout.reconfigure(errors='replace')
W = r'B:\02_GIT CONNECTED\wiki\articles'
checks = {
    W + r'\NOPW Wednesday Episode 8.mediawiki': [
        'Tokuyama, Tokuyama Prefecture', 'held one title',
        '[[KAZUKI (wrestler)|KAZUKI]] def. {{heel}} [[Kengo Vaiahi|Kengo]]'],
    W + r'\NOPW Wednesday Episode 9.mediawiki': [
        'Toyozawa Municipal Gymnasium', 'Toyozawa, Yagikoshu',
        "[[Toyozawa]], Okaiken's second-largest city",
        'in Toyozawa for the block draw', 'second defense ended', '* [[Toyozawa]]'],
    W + r'\NOPW Wednesday Episode 11.mediawiki': [
        'Nagayama, Nagayama Prefecture', '4,200 (sellout)', 'began in June',
        '8-0-1', 'three days abandoned', 'two points short of the playoff',
        'seventeen of his own', '[[Strong Openweight Championship]]',
        'a leader without an army', "the champions' second straight stumble, makes"],
    W + r'\G1 Climax 2026.mediawiki': [
        '(Episodes [[NOPW Wednesday Episode 8|8]] and [[NOPW Wednesday Episode 9|9]])',
        'at [[NOPW Wednesday Episode 8|Episode 8]], with no music',
        'at [[NOPW Wednesday Episode 9|Episode 9]] — clean',
        'to [[KAZUKI]] at [[NOPW Wednesday Episode 8|Episode 8]]',
        "statement at [[NOPW Wednesday Episode 9|Episode 9]]"],
}
banned_map = {
    W + r'\NOPW Wednesday Episode 8.mediawiki': [
        'Ishijima', 'held two titles', '{{tweener}} KAZUKI def. {{heel}} Kengo'],
    W + r'\NOPW Wednesday Episode 9.mediawiki': [
        'Okami Metropolitan', 'in Okami', 'first defense ended', '[[Okami]]'],
    W + r'\NOPW Wednesday Episode 11.mediawiki': [
        '7,500', '9-0-1', 'four days abandoned', 'tiebreaker', 'seven of his own',
        'IGO Strong Openweight', 'faction of one', 'one night after'],
}
bad = 0
for path, needles in checks.items():
    name = path.split('\\')[-1]
    text = open(path, encoding='utf-8').read()
    for n in needles:
        if n not in text:
            print('MISSING:', name, '->', n[:70]); bad += 1
for path, banned in banned_map.items():
    name = path.split('\\')[-1]
    text = open(path, encoding='utf-8').read()
    for b in banned:
        if b in text:
            print('LEFTOVER:', name, '->', b); bad += 1
print('ALL CHECKS PASSED' if bad == 0 else str(bad) + ' PROBLEMS')
