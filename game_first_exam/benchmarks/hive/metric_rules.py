from match_metrics import check


def validate_metrics(final, instance):
    check(final, instance, draws=((0, 0), (0.5, 0.5)))
