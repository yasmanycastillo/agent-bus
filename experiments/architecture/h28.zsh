# Source in the existing Max shell. Never initiate sign-in or inference on load.
unsetopt xtrace
source /home/Yasmany/src/agent-bus/experiments/architecture/h25-max.zsh || return 1
H28_ROOT=/home/Yasmany/.local/share/codec-pilot/H28-zjJlYm

h28b() { _h25ejecutar "$H28_ROOT/B2" "$@" }
h28c() { _h25ejecutar "$H28_ROOT/C2" "$@" }

h28estado() {
  emulate -L zsh
  unsetopt xtrace
  jq -c '{mode,state,remaining,round,accepted}' "$H28_ROOT"/{B2,C2}/run.json || return 1
  if [[ -n ${_h25dev:-} && -n ${_h25bob:-} && $_h25dev != $_h25bob ]]; then
    print 'Dos autorizaciones locales disponibles.'
  else
    print 'Terminal de observación. Para ejecutar, vuelve a la terminal Max autorizada.'
  fi
}

h28manual() {
  emulate -L zsh
  local sha dictamen motivo file="$H28_ROOT/B2/run.json"
  [[ $1 == --live && $# == 1 ]] || { print 'Se requiere --live'; return 1 }
  h28b begin --live || return 1
  while [[ $(jq -r .state "$file") == assigned ]]; do
    h28b produce --live || return 1
    jq -r .sha "$file"
    IFS= read -r 'sha?Traslada el SHA de la entrega > ' || return 1
    h28b review --live --sha="$sha" || return 1
    jq -ac '.reports[-1] | {verdict,reason}' "$file"
    IFS= read -r 'dictamen?Traslada la línea JSON completa del dictamen > ' || return 1
    # Preserve punctuation, quotes and trailing newlines. Never execute model text.
    motivo=$(print -r -- "$dictamen" | jq -esj 'if length==1 then .[0].reason+"." else error("dictamen único") end') || return 1
    h28b decide --live --decision="$(print -r -- "$dictamen" | jq -r .verdict)" --reason="${motivo%.}" || return 1
  done
}

h28ver() {
  emulate -L zsh
  [[ $1 == B2 || $1 == C2 ]] || return 1
  local folder="$H28_ROOT/$1"
  jq '{mode,state,started,finished,elapsed_s,quality,independent,sha,tree,round,manual_code,manual_sha,manual_verdict,reports,exceptions,accepted,G:(.evidence|{current,publication_authorized,context,result})}' "$folder/run.json"
  git -C "$folder/target" status -sb
  git -C "$folder/target" rev-parse main topic 'topic^{tree}'
  git -C "$folder/target" diff --no-ext-diff main topic
}

h28medir() {
  emulate -L zsh
  [[ $1 == B2 || $1 == C2 ]] || return 1
  local data
  data=$("$H25_PY" -I -B -c '
import json,sys
out={}
for key in "secondary_activity attention_s monitoring_s coordination_s blocked_s usable_autonomy_s continuous_s decision_s setup_s routine_interventions exceptional_interventions terminals app_switches clarifications detection_s recovery_tokens".split():
    print(key + (" (completa/parcial/ninguna)" if key=="secondary_activity" else ""), file=sys.stderr,flush=True)
    v=input().strip()
    if v: out[key]=v if key=="secondary_activity" else json.loads(v)
print(json.dumps(out))') || return 1
  _h25ejecutar "$H28_ROOT/$1" metrics --reason "$data"
}
