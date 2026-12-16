# Source in the operator's zsh. Never print or export tokens to the login shell.
unsetopt xtrace
H25_ROOT=/home/Yasmany/.local/share/codec-pilot/H25-2QouFu
H25_PY=/home/Yasmany/src/agent-bus/.venv/bin/python
H25_APP=/home/Yasmany/src/agent-bus/experiments/architecture/direct.py

h25cerrar() {
  unset _h25dev _h25bob
}

h25max() {
  emulate -L zsh
  unsetopt xtrace
  local role token
  if [[ -n ${_h25dev:-} || -n ${_h25bob:-} ]]; then
    print -u2 'Ya hay una autorización en esta terminal. No se generaron otras.'
    return 1
  fi
  if [[ -z ${DISPLAY:-}${WAYLAND_DISPLAY:-} || ! -x "$H25_PY" ]]; then
    print -u2 'Se necesita la terminal gráfica local del operador y el entorno H25.'
    return 1
  fi
  for role in dev bob; do
    print -u2 "Autoriza $role con la misma cuenta Max en el navegador. Límite de espera de 3 minutos."
    # Capture the CLI display in a private PTY. Never send it to a terminal or log.
    token=$("$H25_PY" -I -B - <<'PY'
import json, os, re, shutil, subprocess, sys, tempfile
try:
    env = {k:v for k,v in os.environ.items() if k in (
        "DISPLAY","WAYLAND_DISPLAY","XDG_RUNTIME_DIR","DBUS_SESSION_BUS_ADDRESS",
        "XAUTHORITY","HOME","PATH","USER","LANG","XDG_CURRENT_DESKTOP")}
    cli = shutil.which("claude")
    with tempfile.TemporaryDirectory() as tmp:
        env.update(CLAUDE_CONFIG_DIR=tmp, TERM="xterm-256color", SHELL="/bin/sh")
        if subprocess.check_output([cli,"--version"],env=env,cwd=tmp,stderr=subprocess.DEVNULL,
                                   timeout=10).strip()!=b"2.1.337 (Claude Code)":
            sys.exit(1)
        p = subprocess.run(["/usr/bin/timeout","-k","5","180","/usr/bin/script","-qec",
            "stty cols 512 && exec claude setup-token","/dev/null"],
            cwd=tmp, env=env, capture_output=True, stdin=subprocess.DEVNULL, check=True)
        plain = re.sub(rb"\x1b\[[0-?]*[ -/]*[@-~]",b"",p.stdout)
        tokens = set(re.findall(rb"sk-ant-oat01-[A-Za-z0-9_-]{50,}",plain))
        if len(tokens)!=1:
            sys.exit(1)
        token = tokens.pop().decode("ascii")
        env["CLAUDE_CODE_OAUTH_TOKEN"] = token
        auth = subprocess.run([cli,"auth","status","--json"],env=env,cwd=tmp,
                              capture_output=True,timeout=10,check=True)
        data = json.loads(auth.stdout)
        if not (data.get("loggedIn") and data.get("authMethod")=="oauth_token"
                and data.get("apiProvider")=="firstParty"):
            sys.exit(1)
    sys.stdout.write(token)
except (Exception,KeyboardInterrupt):
    sys.exit(1)
PY
    ) || {
      h25cerrar
      print -u2 "Autorización de $role no comprobada. Detenerse. No pegues códigos ni tokens."
      return 1
    }
    if [[ -z $token || $token == ${_h25dev:-} ]]; then
      h25cerrar
      print -u2 'No se obtuvieron dos valores distintos. Detenerse.'
      return 1
    fi
    if [[ $role == dev ]]; then
      typeset -g +x _h25dev="$token"
    else
      typeset -g +x _h25bob="$token"
    fi
  done
  print 'Dos credenciales OAuth distintas reconocidas localmente. Sin inferencia. Acceso remoto al modelo pendiente.'
}

_h25ejecutar() {
  emulate -L zsh
  unsetopt xtrace
  if (( ${argv[(I)--live]} )); then
    H25_DEV_OAUTH="${_h25dev:-}" H25_BOB_OAUTH="${_h25bob:-}" "$H25_PY" "$H25_APP" "$@"
  else
    "$H25_PY" "$H25_APP" "$@"
  fi
}
h25c() { _h25ejecutar "$H25_ROOT/C2" "$@" }
h25b() { _h25ejecutar "$H25_ROOT/B2" "$@" }
