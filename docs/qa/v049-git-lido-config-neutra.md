---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-config-neutra
commit: eeb3ed2d7d35d74659a9e22b822266fc0ffaa9b6
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 git-lido-config-neutra (E1.732, PR 1283)

- ci: eeb3ed2d7d35d74659a9e22b822266fc0ffaa9b6 verde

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

## Revalidação do delta 1c0b1928..eeb3ed2d (E1.744, volta 3)

Domínio relido (`forge-check parecer delta`): o módulo de pareceres do `bin/` (`config_repassada` repassa só `credential.*` e `safe.directory` das configs de sistema e global, com `--no-includes`, em `GIT_CONFIG_KEY_<n>`), `tests/test_forge_pareceres.py`, as duas specs de mutantes e o fragmento do changelog. O parecer anterior (M1, M2, C2B-M21) vale para o que não mudou.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S1 da segurança: credencial do `origin` https segue lida | `GitLidoConfigNeutra.test_sonda_s1_credential_helper_da_config_global_segue` | `credential.helper` global repassado e `insteadOf` na mesma config sem desvio | passou no head; falha na base (asserção) |
| A1 do review: cópia de outro dono | `GitLidoConfigNeutra.test_safe_directory_da_config_global_segue` | `safe.directory` global repassado; sem ele a cópia é recusada | passou no head; erro na base (exceção) |
| E1.721 (já aprovados) | `test_config_global_do_usuario_ignorada`, `test_config_de_sistema_ignorada`, `ListaFechada.test_git_herdado_nao_desvia_a_leitura` | `insteadOf` global e de sistema; `GIT_*` herdadas | passam no head |

Nenhum teste removido nem enfraquecido: o diff de `tests/test_forge_pareceres.py` só soma 37 linhas (dois testes novos); as specs só reescrevem `de`/`para` para casar com o código novo.

Vermelho antes do verde (`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 1c0b1928 --modulos test_forge_pareceres`, rc=0):
```
vermelho: base=1c0b19284404 head=eeb3ed2d7d35 módulos=test_forge_pareceres (restrito por --modulos)
tests.test_forge_pareceres.GitLidoConfigNeutra.test_safe_directory_da_config_global_segue · H=ok · B=erro · prova (exceção)
tests.test_forge_pareceres.GitLidoConfigNeutra.test_sonda_s1_credential_helper_da_config_global_segue · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=181; prova (asserção)=1; prova (exceção)=1
```
Mutantes do delta, `--base 1c0b1928 --processos 1` (uma chamada por pedido; as duas specs são de pedidos diferentes), rc=0:
```
base=1c0b192844044ed776dec30d32c696f609a0c28f mb=1c0b192844044ed776dec30d32c696f609a0c28f rev=eeb3ed2d7d35d74659a9e22b822266fc0ffaa9b6
forge-mutante: pedido=v049 rev=eeb3ed2d7d35 spec=c95171cf684f46fbf4803348f9947fd6ffc246c321b228ca1000b2375e894b6d
M1 · morreu · bin/forge_pareceres.py:337
M2 · morreu · bin/forge_pareceres.py:337
M3 · morreu · bin/forge_pareceres.py:325
M4 · morreu · bin/forge_pareceres.py:337
C2B-M21 · morreu · bin/forge_pareceres.py:335   (spec v0481-f1p2-c2b-3; C2B-M17 a M24 morreram)
```
Cobertura (`bin/forge-mutante --cobertura --base 1c0b1928`): a guarda nova (linha 325, condição do filtro de itens vazios) está coberta por M3; o repasse (linha 337) por M4; nenhuma condição mudada sem mutante. Zero sobrevivente.

CI: o `gh pr checks 1283` no head eeb3ed2d (igual ao `ls-remote` e ao `headRefOid` do PR) traz verdes a suíte em 10 partes, passos, pareceres, python 3.14, instalação, verificações longas, teto de pulados, catraca e catraca (conferência); só `bateria (espera parecer)` pende, como previsto. Suíte inteira não rerrodada.
