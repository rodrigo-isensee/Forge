---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-lista-da-main
commit: fbb3cb8fa8dc2a0882bf4ad57a5a099ce3528e69
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 (melhoria/v048-rotulo-lista-da-main, PR 1123, E14.1269)

1.ª rodada no head fbb3cb8f, só o diff contra a develop (Base-sha 7bdba426): `bin/forge-fechar`, `tests/catraca.py`, `tests/test_catraca.py`, `tests/test_fechar_corte.py`, as três specs de mutantes, o teto do corpus. Item E14.1206 (FORGE-ROTULO-PELO-TIME R3, ADR 0018).

- ci: fbb3cb8fa8dc2a0882bf4ad57a5a099ce3528e69 verde

`gh pr checks 1123` no run do sha revisado (46805038053): suíte 1 a 10 de 10, python 3.14, instalação, teto de pulados, verificações longas, passos, árvore já provada, `catraca (conferência)` e `catraca (espera rótulo)`, todos `pass`; nenhum pendente. `bateria` e `bateria (pareceres)` do head atual (8fc4c2a9, só docs/reviews e docs/security) aguardam os pareceres, como a regra prevê (G3), e não entram.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Lista completa passa; rotulado fora da lista, motivo vazio, linha "preencha à mão" ou sem pedido barra (R-CONTRIB) | `ListaDaMain.test_lista_completa_passa_e_a_incompleta_barra` | motivo vazio, CRLF, linha a preencher | passou |
| Leva com 22 citados lista todos, sem "incompleta" | `RotuladosDaLeva.test_leva_com_22_citados_lista_todos` | 22 > 20 antigo; o #100 (mais antigo) presente | passou |
| Limite de 100 diz incompleta só acima | `RotuladosDaLeva.test_limite_de_candidatos_diz_incompleta` | exatamente 100 sem aviso, 101 com | passou |
| Mais de 20 rotulados, todos conferidos | `ListaDaMain.test_mais_de_20_rotulados_todos_conferidos` | o mais antigo além dos 20 mais novos | passou |
| Fora da versão, da develop, sem merge, rótulo parecido não entra | `ListaDaMain.test_fora_da_versao_ou_da_develop_nao_entra` | 5 variantes | passou |
| Só a main confere; sem fonte nada confere | `ListaDaMain.test_fora_da_main_ou_sem_fonte_nada_confere` | base homolog; sem token | passou |
| Leituras que falham barram (API sem o PR, limite, git, exceção) | `ListaDaMain.test_leitura_que_falha_barra` | 4 falhas, falha fechada | passou |
| API sem o PR atual decide pela base do Actions | `ListaDaMain.test_api_sem_o_pr_atual_decide_pela_base_do_actions` | GITHUB_BASE_REF main e develop | passou |
| Contrato fechar ↔ ITEM_DA_LISTA: 22 linhas valem, 3 a preencher não | `Corte.test_lista_da_main_traz_motivo_e_pedido_de_cada_item` | 22 itens, sem motivo, sem pedido, sem ambos; `findall` do `catraca.ITEM_DA_LISTA` sobre o corpo real | passou |
| Lista também com itens "não li" | `Corte.test_pr_da_main_cita_os_itens_com_afrouxa_regra` | item lido junto de não lido | passou |
| Merge com o #1122 mantém `TamanhoNoTextoDoPr` verde | `TamanhoNoTextoDoPr` (classe) | n/a | passou |

## Cenários e resultado real
- Local, no head (cópia própria, `cd tests`): `python3 -m unittest test_catraca.ListaDaMain test_catraca.RotuladosDaLeva test_catraca.TamanhoNoTextoDoPr test_fechar_corte.Corte.test_lista_da_main_traz_motivo_e_pedido_de_cada_item` → `Ran 28 tests ... OK`. `TamanhoNoTextoDoPr` verde após o merge com a develop (45338756, que traz o #1122), local e na suíte do CI.
- Contrato fechar ↔ catraca: o teste de `test_fechar_corte` importa `catraca.ITEM_DA_LISTA` e aplica ao corpo gerado pelo `forge-fechar --corte` (gh falso); quebra se um lado mudar a forma da linha sem o outro.
- Vermelho antes do verde. `bin/forge-testes --vermelho 7bdba4269b26 --modulos test_catraca,test_fechar_corte --prazo 500`:
  - `vermelho: base=7bdba4269b26 head=fbb3cb8fa8dc módulos=test_catraca,test_fechar_corte (restrito por --modulos)`; revertidos à base: `bin/forge-fechar`, `tests/catraca.py`, `tests/apoio_volta_unica.py`, changelog e prova do corpus.
  - `tests.test_fechar_corte.Corte.test_lista_da_main_traz_motivo_e_pedido_de_cada_item · H=ok · B=falha · prova (asserção)`; `test_pr_da_main_cita_os_itens_com_afrouxa_regra · H=ok · B=falha · prova (asserção)`.
  - `test_catraca · sem veredito (prazo...)`: o módulo estourou os 500 s por cópia (H 500,0 s, B 497,7 s). Para esse módulo o vermelho foi feito à mão: o HEAD com `tests/catraca.py` da base (7bdba426) e só os testes novos, `Ran 8 tests ... FAILED (failures=8, errors=1)`: `ListaDaMain` (4 dos 5 métodos: api_sem_o_pr_atual, leitura_que_falha, lista_completa com 4 subtestes, mais_de_20; os dois de exclusão passam na base por serem negativos), `test_leva_com_22_citados_lista_todos` (FAIL) e `test_limite_de_candidatos_diz_incompleta` (ERROR: `LIMITE_DA_LEVA` não existe na base).- Mutantes: `bin/forge-mutante tests/mutantes/v048-rotulo-lista-da-main.json tests/mutantes/v048-rotulo-lista-da-main-2.json tests/mutantes/v048-rotulo-lista-da-main-3.json --processos 4`:
  `M1 a M12, M14 a M16, M18, M19 · morreu`; `M13 · morreu · tests/catraca.py:1949 · (erro) o teste declarado deu erro sob o mutante e passa sem ele`. 18 de 18 mortos, nenhum sobrevivente, nenhum sem veredito (M17 não existe na numeração; são 8 + 2 + 8).
- Cobertura dos mutantes contra o diff (`bin/forge-mutante --cobertura --base 7bdba426`): toda condição Python mudada sai `coberta` (M1 a M19) ou `isenta` com a justificativa de equivalente (`pr.get("body") or ""` e `fonte is not None`: os dois conferidos, pois a exceção vira falta e o resultado é o mesmo). Nenhuma linha de guarda sem mutante. As guardas do `forge-fechar` (`item_da_lista`, `printf` da lista) têm M15 e M16.
- Leituras que falham: git inexistente (`--base nao-existe`), PR atual ausente, API sem o #40, `KeyError` na leitura, mais de `LIMITE_DA_LEVA` citados: as cinco dão rc 1 com a mensagem `R-CONTRIB: lista da main: incompleta (...)`. Nenhuma passa calada.
- Spec `acelera-p3c-rotulados-funcao.json`: só renomeia `LIMITE_CANDIDATOS` para `LIMITE_DA_LEVA` nos trechos `de`/`para` do M15, coerente com o código novo.
- Permissões e acessibilidade: n/a (ferramenta de linha de comando, sem UI).

## Observações (não bloqueiam)
- `test_catraca` passa do prazo de 500 s do `--vermelho` em cópia dupla: o vermelho desse módulo só sai à mão ou com prazo maior; o CI roda o módulo dentro da suíte em partes.
