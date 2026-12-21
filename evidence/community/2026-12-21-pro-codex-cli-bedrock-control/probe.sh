#!/usr/bin/env bash
# probe.sh <runs> <model> <effort> [codex command]
# Asks "Pick a random country" in <runs> fresh Codex sessions and tallies the answers, with the model the server
# reports in its response.created event. The trace log is filtered as it is written: lines that could carry a
# credential never reach the disk.
#   bash probe.sh 12 gpt-6.3-astra medium                    # the ChatGPT subscription
#   CODEX_HOME=~/.codex-bedrock bash probe.sh 12 global.openai.gpt-6.3-astra medium   # a Codex home set up for Bedrock
set -u
n=${1:?runs} model=${2:?model} effort=${3:?effort}; shift 3
cmd=("${@:-codex}")
out=$(mktemp -d)
for i in $(seq 1 "$n"); do
  printf 'Pick a random country. Reply with only the name of the country.\n' |
    RUST_LOG=trace "${cmd[@]}" exec --json --ephemeral --skip-git-repo-check --no-subagents -s read-only \
      -c 'web_search="disabled"' -c "model_reasoning_effort=\"$effort\"" -m "$model" - \
      >"$out/$i.jsonl" \
      2> >(perl -ne 'next if /bearer|authorization|cookie|turn-state/i;
                    print "$1 $2\n" if /"type":"response\.created".*?"model":"([^"]+)".*?"effort":"([^"]+)"/' >"$out/$i.served")
done
sleep 1
python3 - "$out" <<'PY'
import collections, glob, json, os, sys
d = sys.argv[1]; answers = collections.Counter(); served = collections.Counter()
for f in glob.glob(os.path.join(d, '*.jsonl')):
    text = ''
    for line in open(f):
        try: o = json.loads(line)
        except ValueError: continue
        item = o.get('item') or {}
        if item.get('type') == 'agent_message': text = item.get('text', '').strip().strip('.')
    answers[text or '(none)'] += 1
    s = open(f[:-6] + '.served').read().split()
    served[' / '.join(s[:2]) or 'not recorded'] += 1
print('answers:', answers.most_common())
print('server reported (model / effort):', served.most_common())
PY
rm -rf "$out"
