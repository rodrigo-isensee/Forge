---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-config-neutra
commit: 1c0b192844044ed776dec30d32c696f609a0c28f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 git-lido-config-neutra (E1.732, PR 1283)

- ci: 1c0b192844044ed776dec30d32c696f609a0c28f verde

Obrigação testada: E1.721, o `git_lido` de `bin/forge_pareceres.py` lê o `origin` sem a config global e sem a de sistema do usuário (um `url.<x>.insteadOf` nelas desviaria o `origin` lido). Sem especificação de UX nem API; a obrigação é a da etapa (R-QA).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.721 config global | `GitLidoConfigNeutra.test_config_global_do_usuario_ignorada` | `insteadOf` na config global do usuário | passou no head; falha na base |
| E1.721 config de sistema | `GitLidoConfigNeutra.test_config_de_sistema_ignorada` | `insteadOf` na config de sistema (`GIT_CONFIG_SYSTEM` via `git` falso no PATH) | passou no head; falha na base |
| regressão das `GIT_*` herdadas | `ListaFechada.test_git_herdado_nao_desvia_a_leitura` (C2B-M21) | `GIT_*` do ambiente | passou; mutante morto |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 17c9e53d --modulos test_forge_pareceres`, FORGE_SUITE_PROCS=1, rc=0):
```
vermelho: base=17c9e53d7214 head=1c0b19284404 módulos=test_forge_pareceres (restrito por --modulos)
tests.test_forge_pareceres.GitLidoConfigNeutra.test_config_de_sistema_ignorada · H=ok · B=falha · prova (asserção)
tests.test_forge_pareceres.GitLidoConfigNeutra.test_config_global_do_usuario_ignorada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=179; prova (asserção)=2
```
Mutantes, só as specs pedidas, `--processos 1`:
```
bin/forge-mutante tests/mutantes/v049-git-lido-config-neutra.json --processos 1
M1 · morreu · bin/forge_pareceres.py:322
M2 · morreu · bin/forge_pareceres.py:323
bin/forge-mutante tests/mutantes/v0481-f1p2-c2b-3.json --ids C2B-M21 --processos 1
C2B-M21 · morreu · bin/forge_pareceres.py:321
```
A spec `v0481-f1p2-c2b-3.json` mudou só o `de`/`para` de C2B-M21 (as duas linhas novas entram no contexto); conferido contra o diff.

Bordas, sonda à mão fora da suíte (git real, config global e XDG com `insteadOf`; controle: o `git remote get-url` puro devolve a URL desviada `https://x/y.git`):
- `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_0`/`GIT_CONFIG_VALUE_0` com `insteadOf` no ambiente: `git_lido` devolve `https://github.com/d/r.git`, sem desvio (o filtro `startswith("GIT_")` já os retira; C2B-M21 o guarda).
- `include.path` na config global ou de sistema apontando para arquivo com `insteadOf`: sem desvio (a config incluída só é lida a partir das globais, que ficam neutras).
- Config XDG com `insteadOf`: sem desvio (`GIT_CONFIG_GLOBAL` definida substitui a global e a XDG).
- Config do próprio repositório: não neutralizada, e não deve ser; é a fonte do `origin` lido e fora do escopo (E1.721 cobre só a global e a de sistema).
Falta de borda: nenhuma bloqueante. `COUNT/KEY_n`, XDG e `include.path` não têm teste próprio; a primeira é guardada por C2B-M21 e as outras seguem das mesmas duas variáveis, que M1 e M2 guardam.

CI: `gh pr checks 1283` no head 1c0b1928: todos os checks concluídos verdes (suíte em 10 partes, passos, pareceres, python 3.14, instalação, verificações longas, teto de pulados); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendem, como previsto. Suíte inteira não rerrodada.
