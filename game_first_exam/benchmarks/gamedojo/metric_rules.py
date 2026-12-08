"""Win and boss-damage metrics; win is the primary binary, damage is retained context."""


def validate_metrics(final, instance):
    metrics = final["metrics"]
    if set(metrics) != {'win', 'boss_damage', 'outcome', 'seconds', 'player_hp'}:
        raise ValueError('wrong metric keys')
    if metrics['win'] not in (0, 1):
        raise ValueError('invalid win')
    if not 0 <= metrics['boss_damage'] <= 1:
        raise ValueError('invalid boss_damage')
    if metrics['outcome'] not in ('win', 'loss', 'timeout'):
        raise ValueError('invalid outcome')
    if metrics['seconds'] < 0 or metrics['player_hp'] < 0:
        raise ValueError('invalid seconds or player_hp')
    if final['success'] != (bool(metrics['win']) and not final['sim_error']):
        raise ValueError('inconsistent success')
