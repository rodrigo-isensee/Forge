---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-forge-testes-mapa-mutante
commit: 40942ad472852fc27ba701ddda43203f2df5a634
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-28
---
# QA: v049, E1.4235 (PR 1896, mapa de testes do forge-mutante)

Base 28756934c2ee1297a40d05eae43ea6ee6d75dcc9. Aprovado: a mudança só no `bin/forge-mutante` passa a levar os dois módulos nos três planos. Ficam dois limites do corte local em diff com mais de um arquivo (A1, A2), sem bloqueio: a suíte inteira continua no CI do PR.

afrouxamento real: não. Nenhum gate, check do CI ou teste muda de veredito; o plano dirigido só ganha módulos, e a suíte inteira roda no CI do PR. O corte local, que é um filtro por orçamento e não um gate, redistribui módulos em diff misto (A1).

- ci: 40942ad472852fc27ba701ddda43203f2df5a634 verde

`gh pr checks 1896` no head: suíte nas 10 partes, `mutação (specs do diff)`, `catraca (conferência)`, `instalação` e `teto de pulados` em `pass`; a `bateria` esperava o parecer.

## Achados

- A1 (recomendado) bin/forge-testes:294 · Os 81 testes novos tomam vaga no corte local: em 40 de 71 pares de bin/forge-mutante com outro arquivo de bin/, hooks/ ou scripts/, saem módulos que antes rodavam. "Nenhum sai", do corpo do PR, não vale no corte.
- A2 (recomendado) bin/forge-testes:295 · Os módulos novos vão ao fim da regra: com bin/forge, forge-check, forge-copia ou forge-fechar no mesmo diff, o corte local não leva os dois; com forge-atualizar, falta o test_forge_abrir_pr. Ficam só para o CI.

## Plano

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O1: quem muda só o `bin/forge-mutante` leva os dois módulos | CT-01, CT-02 | os três planos | passou |
| O2: outra mudança (um arquivo) dá o mesmo plano de antes | CT-03 | todo arquivo rastreado | passou |
| O3: teste novo vermelho sem a correção | CT-02 | base sem a entrada | passou |
| O4: cada linha de guarda mudada tem mutante | CT-04 | a linha da regra | passou |
| O5: nenhum controle mais fraco; diff misto | CT-05 | limite de 1.000 testes | passou, com A1 e A2 |

Permissões, acessibilidade, API: não se aplicam (ferramenta de linha de comando, sem entrada nova).

## Cenários e resultado real

**CT-01, plano pedido na base e no head, sem rodar os testes dele** (`forge-testes --listar bin/forge-mutante` e `--afetados --listar -- bin/forge-mutante`, na árvore da base exportada e no clone do head). Nas duas formas, a única diferença de módulos é a entrada de `test_forge_abrir_pr` e `test_abrir_pr_create_sem_dica`; nenhum sai.

Contagem na árvore do head, com o script da base e o do head:

| Plano de `bin/forge-mutante` | Base | Head |
|---|---|---|
| dirigido | 1211 | 1292 |
| `--afetados`, antes do corte | 2753 | 2834 |
| corte local, com a catraca e o custo | 464 | 545 |

**CT-02, só o teste novo** (`PlanoAfetados.test_forge_mutante_leva_os_testes_que_o_rodam_pelo_forge_abrir_pr`). No head: `Ran 1 test` e `OK`. Vermelho feito à mão, para não rodar o módulo inteiro: árvore do head com o `bin/forge-testes` da base, `FAILED (failures=6)` (dirigido, afetados e corte local, para cada um dos dois módulos).

**CT-03, um arquivo por vez**, script da base contra o do head sobre a mesma árvore: nos 11499 rastreados, o plano dirigido só difere em `bin/forge-mutante`; nos 4745 que casam com o mapa, o plano de afetados com o corte também só difere nele.

**CT-04, mutantes.** A única linha de guarda mudada é a da regra no mapa, e `tests/mutantes/v049-forge-testes-mapa-mutante.json` tem um mutante para cada módulo acrescentado. A rodada é a do CI (`mutação (specs do diff)`, `pass`); não rodei localmente, por instrução do brief (máquina carregada), e não li o log do job.

**CT-05, `bin/forge-mutante` junto de outro arquivo** de `bin/`, `hooks/` ou `scripts/` (71 pares, função `corte_local` com o custo da catraca):

- 40 pares perdem módulo em relação à base. Exemplos: com quase todo `hooks/*`, saem `test_agentes_clone`, `test_agentes_hash_brief`, `test_conformidade_opaco` e `test_hook_ansi_c`.
- Conferido pela linha de comando, base contra head, com `bin/forge-mutante` e `bin/forge_dono.py`: entram os dois módulos novos e saem `test_brief_forma_aceita`, `test_esperar_estado`, `test_hook_ansi_c`, `test_hooks_parecer_pasta`, `test_reval_delta` e `test_textos_dono_f10`.
- Nenhum módulo da regra do próprio `bin/forge-mutante` que a base levava sai.

O envio padrão não roda teste (ENVIO-LEVE no `.githooks/pre-push`): o "antes do envio" deste PR vale para `FORGE_PREPUSH_SUITE=afetados` e para o `forge-testes --afetados` chamado à mão. Isso é anterior ao PR.

Não medi de novo quantas vezes cada módulo carrega o script real (tabela do corpo do PR); só li que o `bin/forge-abrir-pr` chama o `forge-mutante` ao lado dele.
