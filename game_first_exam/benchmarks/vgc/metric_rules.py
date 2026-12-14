"""Check VGC win/loss evidence against the trusted live verdict."""
import math


def validate_metrics(final, instance):
    metrics = final['metrics']
    win = metrics.get('win')
    # Single-game episodes report the binary 0/1 win; multi-game episodes
    # (games_per_episode > 1) report the win rate in [0, 1].
    if type(win) not in (int, float) or not (0 <= win <= 1):
        raise ValueError('invalid native win flag')
    if final['success'] != bool(win >= 0.5):
        raise ValueError('inconsistent success flag')
    if 'completion_score' in metrics or instance['metric_spec']['primary'] == 'completion_score':
        score = metrics.get('completion_score')
        if type(score) not in (int, float) or abs(score - 100 * win) > 1e-9:
            raise ValueError('inconsistent completion score')
    if type(metrics.get('native_return')) not in (int, float) or not math.isfinite(metrics['native_return']):
        raise ValueError('invalid native return')
    if metrics['native_return'] != final['return']:
        raise ValueError('inconsistent native return')
    # Two submissions (slot 0 + slot 1) advance one native turn, so native_steps is
    # half the public step count, not equal to it.
    if (type(metrics.get('native_steps')) is not int or metrics['native_steps'] < 0
            or metrics['native_steps'] > final['steps']):
        raise ValueError('invalid native action count')
