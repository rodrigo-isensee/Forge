---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-endereco-da-copia
commit: 58d00d006c37646e2df731cd3ed1f6df061b66d8
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 3
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, a entrega recusa a cópia com endereço de outro repositório (E900.1370)

Reprovado pelo CI do head: três partes da suíte e um job de mutação caíram, todos por causa do diff. O comportamento pedido funciona nas formas do GitHub. A queda de `test_pasta_neutra_fora_do_tmpdir_do_agente` avisada no brief não apareceu nas anotações.

afrouxamento real: não. A conferência ganha uma recusa e nenhuma das existentes sai; no teste que mudou, os três desfechos seguem com as mesmas asserções, e a spec de mutação antiga só acompanha o recuo da linha.

## Achados

- A1 (bloqueante) tests/test_selo_e_entrega.py:679 · o teste troca o origin antes do brief gerar e alcança o GitHub real: no CI cai com "origin/develop local em 09edac6" (a develop real) na parte 4/10 e no controle da mutação de v0481-d2-no-brief-2.json; sem rede, passa.
- A2 (bloqueante) bin/forge-testes:194 · o teste passou a ler .claude-plugin/plugin.json e o mapa de testes tocados não roda test_selo_e_entrega para esse arquivo; parte 1/10 vermelha em test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo.
- A3 (bloqueante) tests/test_selo_e_entrega.py:634 · o clone --bare novo não recebe remoto_sem_manutencao; parte 6/10 vermelha em test_todo_repositorio_bare_recebe_a_configuracao_no_remoto (acusa a função, linha 621).
- A4 (recomendado) bin/forge_pareceres.py:546 · fora de host/dono/repo o endereço é comparado como texto: em projeto, subgrupo ou porta com e sem .git, https e ssh, e file:// e caminho do mesmo repositório são recusados (reproduzido); contorno: copiar o origin da principal.
- A5 (recomendado) bin/forge_pareceres.py:535 · principal sem origin e cópia apontando para ela (clone à mão) é recusada com "copie o endereço do origin da cópia principal", que não existe (reproduzido); a mensagem não diz o que fazer nesse caso.

## Passos dos achados

- A1: anotações (`gh api .../check-runs/<id>/annotations`) dos check-runs 163650751814 (suíte, parte 4/10) e 163650621417 (mutação). Esperado: o teste não usa rede. Obtido: `brief gerar: recusado: origin/develop local em 09edac6 e o remoto em bce3cad`. `git ls-remote https://github.com/rodrigo-isensee/Forge refs/heads/develop` devolve 09edac6ee609. A leitura neutra do git ignora o `insteadOf` da config do usuário, que é o que leva o endereço do manifesto ao repositório local. Na cópia do QA, o mesmo teste sozinho passou (9 s): depende de o GitHub não responder. Dono: autor.
- A2 e A3: check-runs 163650751758 e 163650751743; não rodei esses módulos aqui (o brief limita a `tests/test_selo_e_entrega.py`). Dono: autor.
- A4: chamada direta a `desvio_do_origin` com dois repositórios de teste. Recusados: `https://host/g/s/r.git` contra `.../r` e contra `git@host:g/s/r.git`; `https://host:8443/o/r.git` contra `.../r`; `ssh://git@host:2222/o/r.git` contra `.../r`; caminho local contra `file://` e contra o mesmo caminho sem `.git`. No Forge, `ssh.github.com:443`, apelido de host SSH e atalho `gh:` resolvido por `insteadOf` do usuário também saem da forma e são recusados; ali o comando de correção dado funciona.
- A5: mesma chamada, sem `origin` na principal e com o `origin` da cópia na pasta da principal. O `forge-copia clone` não cria esse estado (recusa a origem local sem remoto).

## Critério → teste → resultado

| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: cópia que não fala com o repositório do projeto não grava | CT-01 troca por `insteadOf`, `pushInsteadOf` e `include`; CT-02 outro dono, `.` e origin local no Forge; CT-03 clone da área; CT-04 `--worktree` | config da cópia; endereço de outro | recusa; vermelhos na base |
| CA-2: cópia de forge-copia, worktree e clone em `.forge/wt` seguem passando | CT-05 cópia do forge-copia do QA e a principal, modo Forge; CT-03 (caminho relativo) | cópia legítima | passam (leitura do endereço) |
| CA-3: com e sem `.git`, ssh e https | CT-06 sonda das formas | host/dono/repo; subgrupo e porta | passam no GitHub; recusa fora dessa forma (A4) |
| CA-4: a recusa diz o que fazer | CT-07 mensagens das três recusas | endereço lido não sai na mensagem | passou, com a ressalva de A5 |
| CA-5: projeto sem GitHub não quebra | CT-08 origin local; sem origin nas duas cópias | sem origin | passou nas cópias do forge-copia; A4 e A5 nas outras formas |
| CA-6: nada é gravado na recusa | CT-01 a CT-04 (`assert_nao_gravou`, histórico vazio) | `--so-leitura` | passou |

Permissão e navegação por teclado: n/a (ferramenta de linha de comando).

## Cenários e resultado real

- CI do head (`gh pr checks 2039`): falham `suíte (python 3.12)` partes 1, 4 e 6 de 10, `mutação (specs do diff)` de `v0481-d2-no-brief-2.json` e `bateria`. Passam as duas specs `v052-entrega-endereco-da-copia*.json`. `catraca (espera rótulo)` pendente.
- Vermelho antes do verde (à mão: cópia do head com o `bin/` da base 3b3835f68b21, só os 7 testes novos): `Ran 7 tests ... FAILED (failures=8, errors=4)`. Caem os de recusa; `test_insteadof_do_usuario_segue_passando` e `test_forge_por_ssh_segue_passando` passam na base, como guardas de não regressão.
- Mutantes: `forge-mutante --cobertura --base 3b3835f68b21` lista as condições de `bin/forge_pareceres.py` como cobertas por spec declarada; a prova é a do CI. A rodada local de `v0481-d2-no-brief-2.json` não executou (semáforo: máquina acima do teto).
- O módulo `tests/test_selo_e_entrega.py` inteiro passou de 165 s nesta máquina e foi interrompido sem resultado; vale o CI.
- Volta: reteste A1 a A3 com o CI do novo head; A1 pede também que o teste passe com o GitHub ao alcance.
