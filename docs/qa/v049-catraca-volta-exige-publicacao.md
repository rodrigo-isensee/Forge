---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-volta-exige-publicacao
commit: 8ee658d17c4881986130145e7abb7da456bf0e47
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 catraca-volta-exige-publicacao (PR 1512, E1.2337)

- ci: 8ee658d17c4881986130145e7abb7da456bf0e47 verde

CI do `commit:` (run 49553167499, concluído `success`, 27 jobs; só `skipping` as 5 tarefas de push na develop). No head do PR (89c88452, só parecer de review) `gh pr checks 1512`: tudo `pass`, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho. Os 3 jobs `mutação (specs do diff)` (v049-e1819-4, 5 e 6) passam no CI.

Escopo (classe C, guarda): diff 265e408f..8ee658d1 = `tests/catraca.py` (+71 -14: `pareceres_e_espera` com `conferencia`, `pareceres_que_nao_aprovam` com `aprovam`, `publicacoes_do_cli`, `publicacao_dos_aprovados`, `_pareceres_e_espera` / `_pareceres_do_arquivo`, `--publicacoes` e `_main`), `tests/test_catraca.py`, `tests/test_catraca_autoria.py` (novo, 54 testes), 3 specs de mutantes e o fragmento de changelog. Não toca `docs/regras/` nem `tests/config.json`: não afrouxa.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:677 · o comentário do passo "Publicações do PR" diz "Até o PR-4 o JSON só é gravado"; com este PR (o PR-4) o `tests/catraca.py` o lê. Texto velho: atualizar num PR seguinte.

## Critério → teste → resultado
Critérios: A1 a A8 e as condições do PR-4 de `docs/arquitetura/catraca-aprovado-forjado.md` (decisão do dono de 08/12).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 aprovado sem publicação da dona é espera (rc 3), nunca verde; defeito domina a espera | `Abusos.test_a1_*` (4), `Ataques.test_a1_*` (2) | sem nenhuma publicação; só um tipo publicado; texto do status diferente | passa |
| A2 publicação de outro PR, outra branch, commit da base trazida ou outro commit reprova | `test_a2_*` (Ataques 5, Abusos 2) | PR, branch, commit fora do PR | passa |
| A3 contexto ou pasta trocados não valem | `test_a3_*` (3) | `parecer-qa` em pasta de review | passa |
| A4 autor do commit não prova autoria | `test_a4_*` (2) | autor e committer não lidos | passa |
| A5 só a conta da dona (`BASE_REPO`), filtro antes de pegar o mais novo; fork reprova | `test_a5_*` (4), `test_a5_fork_*` | status do bot ou de outra conta; fork | passa |
| A6 comentário editado ou sumido reprova | `test_a6_*` (3) | sha256 do corpo | passa |
| A7 reprovado mais novo, `failure` ou descrição trocada reprova; aprovado novo depois de reprovado vale | `test_a7_*` (7) | ordem no tempo; estado x descrição | passa |
| A8 leitura falha (arquivo ausente, vazio, truncado, aninhado, fora da forma) é rc 1, nunca espera | `LeituraFalha` (9) | falha fechada | passa |
| `--publicacoes` ausente com parecer que aprova reprova; sem aprovado não lê; PR fora da forma reprova | `test_sem_a_opcao_*`, `test_numero_do_pr_*`, `test_sem_parecer_que_aprova_*` | compatibilidade com base antiga; PR não numérico | passa |
| Legítimo passa (3 publicados, riscos-aceitos, CRLF, status mais novo de outra conta) | `Legitimos` (4), `ControlesDePontaAPonta` (3) | sem falso positivo | passa |

## Cenários e resultado real
- Vermelho antes do verde, `bin/forge-testes --vermelho 265e408f7be0b44a0e9feda7ab056180e4846a09 --modulos test_catraca_autoria,test_catraca`, head 8ee658d17c48. A saída da ferramenta saiu truncada (só as linhas `vermelho: base=… head=…`, `revertidos à base: changelog.d/v049-catraca-volta-exige-publicacao.md, tests/catraca.py` e `mantidos no HEAD`, sem a linha de veredito; "fatal library error" do sandbox); por isso a prova foi refeita à mão, em cópia fora da árvore, com o `tests/catraca.py` da base:
  - `tests/catraca.py` da base + testes do HEAD, `python3 -m unittest test_catraca_autoria`: `Ran 54 tests ... FAILED (failures=28)` (ex.: `AssertionError: 0 != 1`, o aprovado sem publicação passa em vez de reprovar).
  - mesmo módulo no head: `Ran 54 tests ... OK`.
- Mutantes das guardas do diff (`bin/forge-mutante`, carga baixa, load1/nproc 0.00):
  - specs 5 e 6: `pedido=v049-e1819-5 rev=8ee658d17c48`; M29 a M38 todos `morreu` (tests/catraca.py:2446, 2549, 2551, 2564, 2569, 2573, 2584, 2587 x3); rc=0.
  - spec 4: M20 a M28 todos `morreu` (tests/catraca.py:2472 a 2490, 2728); rc=0.
  - `bin/forge-mutante --cobertura --base 265e408f7be0b44a0e9feda7ab056180e4846a09`: `base=265e408f7be0 mb=265e408f7be0 rev=8ee658d17c48`; toda condição mudada `coberta` (M32 a M38, e as demais), sem linha de guarda sem mutante e sem sobrevivente. A conferência da lista contra o diff: cada `if`/`elif`/`or`/`and` novo tem mutante.
- Passo `Publicações do PR` relido com os pareceres publicados: extraí o bloco `run` do `ci.yml` para um script e o rodei contra o PR 1512 real (`publicações: 4 commits, 3s`, `publicacoes.json` gravado). Depois `tests/catraca.py --modo pareceres --base 265e408f --head 89c88452 --pr 1512 --publicacoes <json>` com o script do PR: o parecer de review aprovado (publicado pela dona) não gera defeito nem `falta`; sobra só a espera "falta o parecer aprovado" de QA e segurança (rc 3 por desenho, `catraca: espera (falta o parecer aprovado); o check exigido fica pendente, sem vermelho`).
- Nota de transição, sem defeito: o passo `pareceres` do `ci.yml` roda o `catraca.py` da base e só passa `--publicacoes` se a base o declara no `--help` (ci.yml:745). Neste PR a conferência ainda não atua no CI; vale a partir do merge. Os testes acima cobrem o caminho do CLI com a opção.
- Janela de carga: load1/nproc 0.00 no início e no fim da rodada de mutantes (a saída do `forge-mutante` o registra); o semáforo da máquina deu "indisponível no sandbox" e a rodada seguiu pela folga declarada pela própria ferramenta.
- Suíte inteira: no CI (acima), sem rerrodar o sha.
