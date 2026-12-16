# Load only helpers. Never obtains a new credential or starts an agent on source.
unsetopt xtrace
h31() {
  emulate -L zsh
  unsetopt xtrace
  local lab=/home/Yasmany/src/agent-bus
  if (( ${argv[(I)--live]} )); then
    H25_DEV_OAUTH="${_h25dev:-}" H25_BOB_OAUTH="${_h25bob:-}" "$lab/.venv/bin/python" "$lab/experiments/architecture/h31.py" "$@"
  else
    "$lab/.venv/bin/python" "$lab/experiments/architecture/h31.py" "$@"
  fi
}

h31traslado() {
  emulate -L zsh
  local id="$1" record transfer
  shift || return 1
  record=$(h31 summary "$id") || return 1
  [[ $(print -r -- "$record" | jq -r .mode) == B2 ]] || return 1
  case $(print -r -- "$record" | jq -r .state) in
    submitted)
      h31 details "$id" | jq -r .sha
      IFS= read -r 'transfer?Traslada el SHA al revisor > ' || return 1
      h31 review "$id" --sha="$transfer" "$@" ;;
    reviewed)
      h31 details "$id" | jq -ac '.reports[-1] | {verdict,reason}'
      IFS= read -r 'transfer?Traslada la línea JSON del dictamen > ' || return 1
      h31 decide "$id" --verdict="$transfer" "$@" ;;
    *) print 'No corresponde trasladar nada en esta etapa.'; return 1 ;;
  esac
}

h31medir() {
  emulate -L zsh
  local data
  data=$(/home/Yasmany/src/agent-bus/.venv/bin/python -I -B -c '
import json,sys
result={}
for field in "setup_s delegation_s attention_s monitoring_s coordination_s blocked_s usable_autonomy_s continuous_s recovery_s inspection_s decision_s routine_interventions exceptional_interventions recovery_tokens marginal_cost".split():
    print(field, file=sys.stderr, flush=True)
    v=input().strip()
    if v: result[field]=json.loads(v)
print(json.dumps(result))') || return 1
  h31 measure "$1" --reason "$data"
}
