"""Expected frozen bindings for the program submission protocol."""
from pathlib import Path


def bindings(root, instance):
    ROOT = Path(__file__).resolve().parents[1]
    practice = instance['practice_tracks']
    official = instance['official_tracks']
    kit = {f'/app/kit/{p.name}': p for p in (root / 'kit').iterdir() if p.is_file()}
    paths = {
        'environment/Dockerfile': {**kit, '/app/kit/service_connection.py': ROOT / 'shared/connection/service_connection.py'},
        'environment/sim/Dockerfile': {'/srv/practice.py': root / 'practice.py', '/srv/adapter.py': root / 'adapter.py'},
        'tests/Dockerfile': {f'/tests/{n}.py': root / f'{n}.py' for n in ('grader', 'render', 'adapter', 'metric_rules')},
    }
    for df, prefix, tracks in [('environment/Dockerfile', '/app/kit', practice),
                               ('environment/sim/Dockerfile', '/srv/racing', practice),
                               ('tests/Dockerfile', '/srv/racing', official)]:
        paths[df].update({f'{prefix}/tracks/{t}.json': root / f'tracks/{t}.json' for t in tracks})
        if prefix == '/srv/racing':
            paths[df].update({f'{prefix}/native/{p.relative_to(root / "native")}': p
                for p in (root / 'native').rglob('*') if p.is_file()})
            for n in ('package.json', 'package-lock.json'):
                paths[df][prefix + '/' + n] = root / n
    paths['tests/Dockerfile']['/srv/racing/kit/baseline-driver.js'] = root / 'kit/baseline-driver.js'
    paths['tests/Dockerfile']['/tests/SOURCE.json'] = root / 'SOURCE.json'
    return paths
