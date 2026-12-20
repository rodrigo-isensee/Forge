---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-resto
commit: 0d912de9f69fa8210216c62dd48cda65e52e7c4b
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049, decisão de negócio só com o dono, resto (PR 1604, E1.2971)

Etapa E1.3000. Diff do head contra a `develop`: `agents/devops-engineer.md` (item 4 encurtado, item 6 com um acréscimo) e o fragmento `changelog.d/v049-decisao-negocio-resto.md`. O `agents/jarvis.md` não está mais no diff (voltou ao texto do núcleo na E1.2984). Sem código de produção e sem teste novo ou mudado no diff: não há vermelho antes do verde a colar.

- ci: 0d912de9f69fa8210216c62dd48cda65e52e7c4b verde

Leitura do `gh pr checks` do head: suíte 3.12 (10 partes), python 3.14, instalação, mutação (lista e specs do diff), verificações longas, teto de pulados e `catraca (conferência)` em sucesso; só `bateria (espera parecer)` pendente, que espera este parecer e o de review.

## Achados
- A1 (bloqueante) agents/devops-engineer.md:17 · O item 6 não traz a resposta ao teste de negócio da `kanban-scrum` por achado, que o cartão E1.2971 e o corpo do PR prometem (`R-DECISAO`). Só ficou "negócio é `(negocio)`: sim ou dúvida, ao dono sem cartão", sem apontar o teste; mutante que o apaga sobrevive.
- A2 (recomendado) changelog.d/v049-decisao-negocio-resto.md:2 · O corpo do PR ainda descreve mudança no passo 6 do `agents/jarvis.md`, que não está mais no diff (E1.2984); o fragmento do changelog diz o contrário do corpo. Alinhar o corpo ao diff antes do merge.

## Critério → teste → resultado
Sem especificação de UX nem `CA-n` neste pedido de texto: as obrigações vêm do corpo do PR (o que muda) e da `R-DECISAO`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| devops responde ao teste de negócio por achado, como os outros 4 portões | nenhum cobre o devops: `tests/test_teste_de_negocio.py` (`PARECERES`) lista security, tech-lead, qa e ux | o texto do devops sem a referência ao teste | falhou: texto ausente e sem teste (A1) |
| `(negocio)` com sim ou dúvida vai ao dono sem cartão no devops | a frase só existe no devops, sem teste que a leia | frase removida | mutante sobreviveu (A1) |
| item 4 encurtado sem perder obrigação | `tests/test_achado_teto_doc.py`, invariantes de `tests/config.json` (devops) | invariantes do devops intactos | passou; "reimplanta a anterior; migração com volta, do dev da stack" mantém as duas obrigações |
| devops fica no teto de linhas | `tests/test_achado_teto_doc.py` | teto do arquivo | passou |
| nenhum agente de parecer manda `(negocio)` a cartão | `tests/test_teste_de_negocio.py`, `tests/evals/test_erros_por_papel.py` | os 4 portões listados | passou, mas devops fora da lista |

## Testes rodados (só afetados; a máquina está com carga alta)
`python3 -m unittest tests.test_achado_teto_doc tests.test_teste_de_negocio tests.test_textos_ci_custo tests.test_skills_v0442 tests.evals.test_erros_por_papel`: `Ran 54 tests`, `OK (expected failures=3)`. A suíte inteira vale pelo check-run do CI acima.

## Mutação no diff (à mão, cópia da árvore, desfeita depois)
Mutante: tirar de `agents/devops-engineer.md` o acréscimo "sim ou dúvida, ao dono sem cartão" do item 6. Os módulos `test_teste_de_negocio`, `test_achado_teto_doc` e `evals.test_erros_por_papel` seguem `OK (expected failures=3)` (45 testes): sobrevive. Nenhum teste lê o texto novo; a árvore voltou limpa (`git status` vazio).

## O afrouxamento do título
O título do PR não traz `afrouxa-regra` e a `catraca (conferência)` passou: não há rótulo pendente do dono. O afrouxamento não é real: o item 4 do devops foi só encurtado e o diff não remove invariante de `tests/config.json` nem trecho de regra com ID.

## Janela de carga
O cgroup não expõe `cpu.pressure` neste ambiente (arquivo ausente); só rodei os 54 testes afetados, em cerca de 3 segundos. A rodada é curta e não mede velocidade nem E2E: a janela não muda o veredito.

## Parecer
Reprovado por A1: o texto que o cartão pedia ao devops não chegou ao head e nenhum teste o guarda, então o corte "resto" fica sem prova. Correção do autor: restaurar no item 6 a referência ao teste de negócio da `kanban-scrum` por achado (a frase literal dos outros portões) e incluir `agents/devops-engineer.md` em `PARECERES` de `tests/test_teste_de_negocio.py`, em commit de teste próprio, cabendo no teto do arquivo; depois, vermelho antes do verde com `bin/forge-testes --vermelho`. Fora isso, nada quebra.
