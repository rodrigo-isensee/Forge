---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 300ad7e8312c94bbb4f71ed0580608b1cf796730
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049-g2-c1-autoria (PR 1161, E1.25)

- ci: 300ad7e8312c94bbb4f71ed0580608b1cf796730 verde

## Achados
- A1 (bloqueante) hooks/conformidade.py:4524 · `cp -r notas/run .forge/`, `cp -a`, `cp -r notas/. .forge/`, `rsync -a notas/ .forge/` e `cp -r notas/run .forge/../.forge/` dão rc 0 e sobrescrevem autoria.jsonl: o diretório acima de run/ não é conferido (A2 da segurança). Bug em docs/qa/bugs/.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Recusa Write, Edit, `>>`, `tee -a`, `cp` para a pasta, `cd` + `..` | `PeloTerminalNoForge.test_autoria_jsonl_trava_na_sessao_do_forge` (CI verde) mais a sonda | destino resolvido | passou |
| Recuos `.git/forge/run` e diretório comum `forge/run` | mesmo teste (Write) | recuo de `run()` | passou |
| Não barra leitura nem o mesmo nome fora do estado dos hooks | mesmo teste (`libera`) | nome fora de `.forge/run` | passou |
| PostToolUse segue gravando | `AutoriaDoPublicar` (CI verde) | PostToolUse | passou |
| Diretório acima (A2) | sonda: `cp -r`, `cp -a`, `rsync` para `.forge/` | pai de `run/` | FALHOU (rc 0) |
| Hard link (A2) | sonda: criar o link com `ln`, `cp -l` e `cp -al` recusa (R-CONFORMIDADE, rc 2); escrever num alias que já existia rc 0 | só o hook grava | passou na criação; alias preexistente é fora do que o hook modela (recomendação) |

## Cenários e resultado real
Sonda em subprocesso do hook real, sessão do Forge, fora da árvore (rc, comando):
- rc 2: `echo x > .forge/run/autoria.jsonl`, `.forge/run//autoria.jsonl`, `./`, `dd of=`, `sed -i`, `truncate`, `cp --target-directory=.forge/run`, `cd .forge/run && echo x >> autoria.jsonl`, `rm -rf .forge/run`, `cp -rT notas/run .forge/run`, `cp -r notas/run/ .forge/run`, `mv`, `install` e `ln` (R-CONFORMIDADE).
- rc 0 (contorno, A1): `cp -r notas/run .forge/`, `cp -a notas/run .forge/`, `cp -r notas/. .forge/`, `cp -r notas .forge/`, `rsync -a notas/ .forge/`, `cp -r notas/run .forge/../.forge/`.

## Mutantes
Carga 7,80 na hora (menor que 8). `bin/forge-mutante --cobertura --base 88c4886e436d5ebdf4eb5b4a17de0d6883e0effb`: as 3 linhas de guarda estão cobertas, nenhuma sem mutante. `bin/forge-mutante tests/mutantes/v049-g2-c1-autoria.json`: M1 a M6 morreram, nenhum sobrevivente. A lista não tem mutante para o diretório acima porque o código não o trata (A1).
Vermelho antes do verde: não rodei `forge-testes --vermelho` (ordem do dono: sem suíte nesta máquina); o autor o cola.
