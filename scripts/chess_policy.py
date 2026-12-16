"""Host-side rules for the Chess 0.1.3 candidate."""

import json
from pathlib import Path


STRICT_POLICY = 'self-authored-stdlib-offline-v1'
MODEL_HOSTS = ['api.deepseek.com']
TASK_NAME = 'chess-match-i01-standard'
ROOT = Path(__file__).resolve().parents[1]
FROZEN_TASK = ROOT / 'game_first_exam/tasks/chess' / TASK_NAME
RESEARCH_TASKS = frozenset(
    f'chess-research-{opening}-{policy}-standard'
    for opening in ('italian', 'french')
    for policy in ('h', 'm', 's')
)

V02_TASKS = frozenset(
    f'chess-v02-{opening}-{policy}-standard'
    for opening in ('italian', 'french')
    for policy in ('h', 's', 's2-512')
) | {'chess-v02-standard-start-standard'}


def strict_task(task):
    path = task / 'tests/instance.json'
    return path.is_file() and json.loads(path.read_text()).get('tool_policy') == STRICT_POLICY


def validate_task_network(config):
    agent = config['agent']
    environment = config['environment']
    verifier = config['verifier']
    if (config.get('steps') or agent != {'timeout_sec': 600, 'network_mode': 'allowlist',
                                         'allowed_hosts': MODEL_HOSTS}
            or environment.get('network_mode') != 'no-network' or environment.get('allowed_hosts')
            or 'environment' in verifier
            or verifier.get('allowed_hosts')):
        raise ValueError('Chess requires its frozen agent, environment and verifier network policy')


def validate_job(job, task):
    from harbor.models.trial.config import AgentConfig, EnvironmentConfig, VerifierConfig

    from task_conventions import digest, task_dir

    if task.name == TASK_NAME:
        canonical = FROZEN_TASK
        profiles = ('oracle', 'nop', 'codex-deepseek-chess')
    elif task.name in RESEARCH_TASKS | V02_TASKS:
        canonical = task_dir(task.name)
        profiles = ('nop', 'codex-deepseek-chess')
    else:
        raise ValueError('Chess requires a registered frozen task')
    expected = (canonical / 'DIGEST').read_text().strip()
    if digest(task) != expected or (task / 'DIGEST').read_text().strip() != expected:
        raise ValueError('Chess requires the frozen task and Compose files')
    agents = [AgentConfig.model_validate(json.loads((ROOT / f'configs/harbor/{name}.json').read_text())['agents'][0])
              for name in profiles]
    if (job.agents[0] not in agents
            or job.environment not in (EnvironmentConfig(), EnvironmentConfig(type='docker'))
            or job.verifier != VerifierConfig()
            or job.timeout_multiplier != 1 or job.agent_timeout_multiplier not in (None, 1)
            or job.verifier_timeout_multiplier not in (None, 1) or job.agent_setup_timeout_multiplier not in (None, 1)
            or job.n_concurrent_trials != 1 or job.extra_instructions or job.extra_instruction_paths
            or job.user_agent or job.artifacts):
        raise ValueError('Chess requires its frozen Harbor profile without agent, network, resource or instruction overrides')
