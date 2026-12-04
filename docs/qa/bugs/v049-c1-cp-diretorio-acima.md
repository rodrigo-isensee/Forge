# v049-c1: cp -r e rsync para o diretório acima de run/ sobrescrevem autoria.jsonl

- Severidade: alta (a trava de autoria do M9.2 se contorna pelo terminal, em toda sessão do Forge)
- Responsável sugerido: autor do hook (`autoria_a_mao`, `hooks/conformidade.py:4524`)
- Ambiente: head 300ad7e8, sessão do Forge, o `PreToolUse:Bash` do `conformidade` real, em sonda fora da árvore

## Passos
Com `.forge/run/autoria.jsonl` e `notas/run/autoria.jsonl`: `cp -r notas/run .forge/`, `cp -a notas/run .forge/`, `cp -r notas/. .forge/`, `cp -r notas .forge/`, `rsync -a notas/ .forge/`, `cp -r notas/run .forge/../.forge/`.

## Esperado e obtido
Esperado: rc 2, R-REVIEW, como em `cp -r notas/run/ .forge/run` e `cp notas/autoria.jsonl .forge/run/` (rc 2). Obtido: rc 0 nos seis. O alvo resolvido é `.forge` (ou o pai dele), que `autoria_a_mao` não reconhece: só confere `alvo` e `alvo/autoria.jsonl`, nunca o destino que contém `run/`.

## Evidência
Sonda em subprocesso do hook real; saídas na seção "Cenários e resultado real" do parecer.
