"""Free runtime check of Harbor's Docker phase policies on a compatible Linux host."""

import argparse
import asyncio
import json
import shlex
import socket
import tomllib
from pathlib import Path
from uuid import uuid4

from harbor.environments.docker.docker import DockerEnvironment
from harbor.models.task.config import TaskConfig
from harbor.models.task.verifier_mode import resolve_effective_verifier_env_config
from harbor.models.trial.config import AgentConfig, EnvironmentConfig
from harbor.models.trial.paths import TrialPaths
from harbor.trial.network_policy import resolve_trial_network_plan


PROBE = """
import json, socket, sys, urllib.error, urllib.request
agent = sys.argv[1] == 'agent'
address = sys.argv[2]
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def request(url):
    try:
        with opener.open(url, timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except (OSError, urllib.error.URLError) as error:
        return type(error).__name__

def direct():
    try:
        with socket.create_connection((address, 443), timeout=5):
            return 'connected'
    except OSError as error:
        return type(error).__name__

observed = {
    'model': request('https://api.deepseek.com/models'),
    'unlisted': request('https://pypi.org/'),
    'direct_ip': direct(),
}
if sys.argv[1] != 'verifier':
    from game_client import GameClient
    observed['game'] = GameClient(startup_timeout=30).spec()['protocol']
    assert observed['game'] == 'game-standard/2.2', observed
print(json.dumps(observed), flush=True)
if agent:
    assert observed['model'] == 401, observed
else:
    assert not isinstance(observed['model'], int), observed
assert not isinstance(observed['unlisted'], int) and observed['direct_ip'] != 'connected', observed
"""


async def diagnose(task, out):
    config = TaskConfig.model_validate(tomllib.loads((task / 'task.toml').read_text()))
    verifier_config = resolve_effective_verifier_env_config(config, None)
    plan = resolve_trial_network_plan(config, AgentConfig(), EnvironmentConfig(), None,
                                      verifier_mode=config.verifier.environment_mode)
    # A known reachable disallowed target provides a direct-IP negative control.
    address = socket.getaddrinfo('pypi.org', 443, socket.AF_INET, socket.SOCK_STREAM)[0][4][0]
    with socket.create_connection((address, 443), timeout=5):
        pass
    for role, directory, environment_config, baseline, phases in (
        ('main', 'environment', config.environment, plan.agent_env_baseline,
         [('setup', plan.agent_env_baseline), ('agent', plan.agent_phase),
          ('reset', plan.agent_env_baseline)]),
        ('verifier', 'tests', verifier_config, plan.verifier_env_baseline,
         [('verifier', plan.verifier_phase)]),
    ):
        paths = TrialPaths(out / role)
        paths.trial_dir.mkdir()
        environment = DockerEnvironment(task / directory, f'chess-egress-{role}', uuid4().hex[:16], paths,
                                        environment_config, network_policy=baseline,
                                        phase_network_policies=[policy for _, policy in phases])
        try:
            await environment.start(force_build=False)
            for phase, policy in phases:
                await environment.set_network_policy(policy)
                print(json.dumps({'phase': phase, 'policy': policy.network_mode.value,
                                  'hosts': list(policy.allowed_hosts)}), flush=True)
                command = f'python3 -c {shlex.quote(PROBE)} {phase} {shlex.quote(address)}'
                result = await environment.exec(command, timeout_sec=65)
                print(result.stdout, flush=True)
                if result.return_code:
                    raise RuntimeError(f'{phase} failed: {result.stderr}')
        finally:
            await environment.stop(delete=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    asyncio.run(diagnose(args.task.resolve(), args.output.resolve()))
