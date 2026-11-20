"""Run the synthetic context cases against a loopback-only llama.cpp server."""
import argparse
import hashlib
import json
import platform
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    from tools.context_smoke import load_cases
    from tools.context_budget import ROOT, contexts
except ModuleNotFoundError:
    from context_smoke import load_cases
    from context_budget import ROOT, contexts


def run(port, model, binary, revision, runtime_version, output):
    if not 1 <= port <= 65535:
        raise ValueError('invalid loopback port')
    base = f'http://127.0.0.1:{port}'
    artifacts = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (model, binary)}
    rows = []
    payloads = contexts()
    for case in load_cases(ROOT / 'tests/context/requests.json'):
        payload = payloads[case['context']][1]
        body = dict(messages=[{'role': 'system', 'content': payload}, {'role': 'user', 'content': case['request']}],
                    temperature=0, max_tokens=256, seed=0, chat_template_kwargs={'enable_thinking': False})
        request = urllib.request.Request(base + '/v1/chat/completions', json.dumps(body).encode(),
                                         headers={'Content-Type': 'application/json'})
        # Disable proxies even when the operator has configured an HTTP proxy.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(request, timeout=180) as response:
            result = json.load(response)
        choice = result['choices'][0]
        rows.append(dict(**case, payload_sha256=hashlib.sha256(payload.encode()).hexdigest(),
                         input_tokens=result['usage']['prompt_tokens'],
                         output_tokens=result['usage']['completion_tokens'],
                         finish_reason=choice['finish_reason'], response=choice['message']['content']))
        report = dict(checked=datetime.now(timezone.utc).isoformat(), platform=platform.platform(),
                      model_revision=revision, runtime_version=runtime_version, artifact_sha256=artifacts,
                      decoding={'temperature': 0, 'max_tokens': 256, 'seed': 0, 'enable_thinking': False},
                      expected_cases=5, status=('executed; requires review against each case rubric' if len(rows) == 5 else 'partial'), cases=rows)
        output.write_text(json.dumps(report, indent=2, ensure_ascii=True) + '\n')
        print(case['id'], rows[-1]['input_tokens'], choice['finish_reason'], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18089)
    parser.add_argument('--model', required=True, type=Path)
    parser.add_argument('--server-binary', required=True, type=Path)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--runtime-version', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    run(args.port, args.model, args.server_binary, args.revision, args.runtime_version, args.output)


if __name__ == '__main__':
    main()
