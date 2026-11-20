"""Optional Apple Silicon local smoke run. Uses only public context and synthetic cases."""
import argparse
import hashlib
import importlib.metadata
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

try:
    from tools.context_budget import ROOT, contexts
except ModuleNotFoundError:
    from context_budget import ROOT, contexts


def load_cases(path):
    cases = json.loads(path.read_text())
    if len(cases) != 5 or len({case['id'] for case in cases}) != 5:
        raise ValueError('expected five distinct synthetic requests')
    available = contexts()
    for case in cases:
        if case['context'] not in available or not case['request'] or not case['review']:
            raise ValueError('invalid smoke case')
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, type=Path, help='local MLX model directory; no API calls')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if not args.model.is_dir():
        parser.error('model directory does not exist')
    from mlx_lm import load, generate
    from mlx_lm.sample_utils import make_sampler
    cases = load_cases(ROOT / 'tests/context/requests.json')
    revision = (args.model / 'revision.txt').read_text().strip()
    config = json.loads((args.model / 'config.json').read_text())
    context_window = config['max_position_embeddings']
    if not isinstance(context_window, int) or context_window <= 0:
        raise ValueError('invalid model context window')
    artifacts = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                 for path in sorted(args.model.iterdir())
                 if path.suffix in ('.json', '.safetensors')}
    model, tokenizer = load(str(args.model))
    payloads = contexts()
    rows = []
    for case in cases:
        payload = payloads[case['context']][1]
        messages = [{'role': 'system', 'content': payload}, {'role': 'user', 'content': case['request']}]
        prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        input_tokens = len(tokenizer.encode(prompt))
        if input_tokens + 256 > context_window:
            raise ValueError(f"{case['id']}: input plus response exceeds model context window")
        response = generate(model, tokenizer, prompt=prompt, max_tokens=256, sampler=make_sampler(temp=0))
        rows.append(dict(**case, payload_sha256=hashlib.sha256(payload.encode()).hexdigest(),
                         input_tokens=input_tokens, response=response))
        # Preserve completed calls even if a later call fails.
        report = dict(checked=datetime.now(timezone.utc).isoformat(), model_path=args.model.name,
                      model_revision=revision, model_artifact_sha256=artifacts, context_window=context_window,
                      platform=platform.platform(), mlx_lm=importlib.metadata.version('mlx-lm'),
                      decoding={'temperature': 0, 'max_tokens': 256, 'enable_thinking': False},
                      expected_cases=5, status=('executed; requires human review against each case rubric' if len(rows) == 5 else 'partial'), cases=rows)
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=True) + '\n')
        print(case['id'], rows[-1]['input_tokens'], flush=True)


if __name__ == '__main__':
    main()
