"""Reproduce exam.js points using trusted native stationary state and shot events."""
import math

BALL_RADIUS = 0.03275
PARTS = ('proximity_points', 'carom_points', 'pot_points', 'zone_points')


def score(layout, result):
    paper = layout['paper']
    zones = layout['zones']
    zone_max = sum(len(z['ids']) for z in zones)
    max_points = zone_max + (0 if paper == 'snooker' and layout['no_pot'] else 3)
    points = dict.fromkeys(PARTS, 0)
    if result is not None:
        events = result['events']
        native_balls = result['balls']
        if paper == 'threecushion':
            d = min((e['value'] for e in events if e['type'] == 'Proximity' and e['a'] == 0),
                    default=math.inf)
            points['proximity_points'] = sum(d <= n * BALL_RADIUS for n in (2, 3, 4))
        if paper in ('libre', 'sagu'):
            # The upstream exam treats ball 0 as the scoring cue in these papers.
            hits = {e['b'] if e['a'] == 0 else e['a'] for e in events
                    if e['type'] == 'Collision' and 0 in (e['a'], e['b'])}
            points['carom_points'] = 3 * int(
                (set(layout['carom_ids']) <= hits) if paper == 'sagu' else len(hits) >= 2
            )
        if paper not in ('threecushion', 'libre') and not layout['no_pot']:
            points['pot_points'] = 3 * sum(e['type'] == 'Pot' and e['a'] != 0 for e in events)
        for z in zones:
            points['zone_points'] += sum(
                b['id'] in z['ids'] and (((b['x'] - z['x']) / z['rx']) ** 2
                                          + ((b['y'] - z['y']) / z['ry']) ** 2 <= 1)
                for b in native_balls
            )
    raw = sum(points.values())
    return {**points, 'raw_points': raw, 'max_points': max_points,
            # Keep upstream overflow visible as raw points. The common metric is bounded.
            'exam_fraction': min(raw / max_points, 1.0), 'full_points': raw >= max_points}


def validate_metrics(final, instance):
    m = final['metrics']
    layout = instance['layout']
    evidence = m['shot']
    if final['steps'] not in (0, 1) or (evidence is None) != (final['steps'] == 0):
        raise ValueError('shot presence differs from official shot count')
    if (final['terminated'], final['truncated']) != (evidence is not None, False):
        raise ValueError('invalid single-shot termination')
    if evidence is not None:
        if [b['id'] for b in evidence['balls']] != list(range(len(layout['balls']))):
            raise ValueError('unexpected final ball inventory')
        if type(evidence['ticks']) is not int or not 1 <= evidence['ticks'] <= 90 * 512:
            raise ValueError('invalid native shot duration')
    expected = score(layout, evidence)
    if any(m[key] != val for key, val in expected.items()):
        raise ValueError('score differs from native evidence')
    if final['success'] != expected['full_points'] or final['return'] != expected['exam_fraction']:
        raise ValueError('inconsistent primary score')
