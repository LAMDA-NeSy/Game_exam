"""Trusted PTCG configuration; no native engine imports."""
from config_schema import validate_engine_versions

SCHEMA_VERSION = '1.0.0'
BENCHMARK = 'ptcg'
FIELDS = {'deck1', 'deck2', 'opponent_policy', 'engine_versions', 'engine_commit'}
METRICS = {'win', 'completion_score', 'native_return', 'native_steps'}
PROFILES = {'native-observation-v1'}
REDUCERS = {('family_macro', '1.0.0')}
DECKS = {'charizard_ex', 'gholdengo_ex', 'miraidon_ex', 'lugia_archeops', 'gardevori_ex'}
OPPONENT_POLICIES = {'random', 'greedy', 'first'}
ENGINE_COMMIT = '92c3cc4fe85a26f102d7bb6b3e8be7678512d2e5'
ENGINE_VERSIONS = {'ptcg-engine': '0.1.0'}


def validate(value):
    validate_engine_versions(value['engine_versions'], ENGINE_VERSIONS)
    if value['engine_commit'] != ENGINE_COMMIT:
        raise ValueError('unsupported ptcg-engine source')
    if value['deck1'] not in DECKS or value['deck2'] not in DECKS:
        raise ValueError('unsupported deck')
    if value['opponent_policy'] not in OPPONENT_POLICIES:
        raise ValueError('unsupported opponent policy')
