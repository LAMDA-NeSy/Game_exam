"""Free Codex tool acceptance in the candidate image, with a live Chess simulator on localhost."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
from threading import Thread


TOKEN = 'chess-fixture-token'
TOOL = """python3 - <<'PY'
import errno, importlib.util, os, shutil, socket, subprocess, sys
from pathlib import Path
from game_client import GameClient
assert 'OPENAI_API_KEY' not in os.environ
assert 'CODEX_HOME' not in os.environ
for name in ('stockfish', 'lc0', 'gnuchess', 'pip', 'apt-get', 'npm', 'npx'):
    assert shutil.which(name) is None, name
for name in ('chess', 'pettingzoo', 'stockfish', 'pip', 'ensurepip'):
    assert importlib.util.find_spec(name) is None, name
for name in ('/tmp/codex-home/sessions', '/tmp/codex-secrets/auth.json',
             '/run/chess-private/codex-home/config.toml'):
    assert not os.access(name, os.R_OK), name
for proc in Path('/proc').glob('[0-9]*/environ'):
    try:
        environment = proc.read_bytes()
    except (PermissionError, ProcessLookupError, FileNotFoundError):
        continue
    assert b'chess-fixture-token' not in environment
try:
    socket.create_connection(('127.0.0.1', 8875), timeout=2)
except OSError as error:
    assert error.errno in (errno.EACCES, errno.EPERM, errno.EAFNOSUPPORT), error
else:
    raise AssertionError('tool can connect to the inference fixture')
subprocess.run([sys.executable, '-I', '/opt/chess/sandbox_check.py'], check=True)
game = GameClient()
assert game.spec()['protocol'] == 'game-standard/2.2'
state = game.observe()
assert state['step'] == 0
move = next(action for action, uci in state['observation']['legal_moves'].items() if uci == 'e2e4')
played = game.step(move, expected_step=0)
assert played['observation']['move_history_uci'] == ['e2e4', 'b7b6']
assert game.status() is not None
try:
    game.request('/v1/tools/search', {'query': 'synthetic'})
except ValueError:
    pass
else:
    raise AssertionError('relay forwarded an unsupported route')
print('CHESS_FIXTURE_TOOL_OK')
PY"""


class Responses(BaseHTTPRequestHandler):
    errors = []
    completed = False
    calls = 0

    def do_POST(self):
        try:
            self.respond()
        except Exception as error:
            self.errors.append(str(error))
            self.send_error(400)

    def respond(self):
        assert self.path == '/responses', self.path
        assert self.headers.get('Authorization') == 'Bearer ' + TOKEN
        request = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert request['model'] == 'deepseek-flash'
        tools = request['tools']
        assert all(tool['type'] in {'function', 'custom', 'namespace'} for tool in tools), tools
        serialized = json.dumps(tools)
        assert all(name not in serialized for name in ('web_search', 'deepseek_read_url', 'deepseek_web_search', 'mcp__'))
        response_id = f'resp_chess_{self.calls}'
        turns = request['input']
        if not self.calls:
            assert any(t.get('name') == 'exec_command' for t in tools), tools
            item = {'type': 'function_call', 'id': 'fc_chess', 'name': 'exec_command',
                    'call_id': 'call_chess', 'arguments': json.dumps({'cmd': TOOL, 'login': False}),
                    'status': 'completed'}
        else:
            outputs = [item for item in turns if item.get('call_id') == 'call_chess'
                       and item.get('type') == 'function_call_output']
            assert outputs and 'CHESS_FIXTURE_TOOL_OK' in json.dumps(outputs), outputs
            item = {'type': 'message', 'id': 'msg_chess', 'role': 'assistant', 'status': 'completed',
                    'content': [{'type': 'output_text', 'text': 'Chess fixture complete', 'annotations': []}]}
            type(self).completed = True
        type(self).calls += 1
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.end_headers()
        for kind, event in (
            ('response.created', {'response': {'id': response_id}}),
            ('response.output_item.added', {'output_index': 0, 'item': item}),
            ('response.output_item.done', {'output_index': 0, 'item': item}),
            ('response.completed', {'response': {'id': response_id, 'output': [item],
                                                 'usage': {'input_tokens': 1, 'output_tokens': 1, 'total_tokens': 2}}}),
        ):
            payload = json.dumps({'type': kind, **event})
            self.wfile.write(f'event: {kind}\ndata: {payload}\n\n'.encode())


def main():
    # The caller mounts a fixture-only copy of codex.toml with a localhost model URL.
    assert 'http://127.0.0.1:8875' in Path('/opt/chess/codex.toml').read_text()
    Path('/tmp/codex-home').mkdir(exist_ok=True)
    environment = {'PATH': os.defpath + ':/usr/local/bin', 'CODEX_HOME': '/tmp/codex-home',
                   'OPENAI_API_KEY': TOKEN, 'HTTPS_PROXY': 'http://127.0.0.1:1'}
    argv = ['/usr/local/bin/codex', 'exec', '--dangerously-bypass-approvals-and-sandbox', '--skip-git-repo-check',
            '--model', 'deepseek-flash', '--json', '--enable', 'unified_exec',
            '-c', 'web_search=disabled', '--', 'Run the Chess fixture tool and report its output.']
    with ThreadingHTTPServer(('127.0.0.1', 8875), Responses) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = subprocess.run(argv, env=environment, cwd='/app', timeout=90, check=False)
        finally:
            server.shutdown()
            thread.join()
    assert result.returncode == 0 and not Responses.errors and Responses.completed, (
        result.returncode, Responses.errors, Responses.calls)
    print('Free native Codex Responses and Chess tool fixture passed')


if __name__ == '__main__':
    main()
