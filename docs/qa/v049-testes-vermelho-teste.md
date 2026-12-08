---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-vermelho-teste
commit: 72d3ed840988502fb070fc7f9b024cb21f26b609
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (E1.925, FORGE-TESTES-VERMELHO-POR-CLASSE, fatia `M.Classe.teste`, PR 1312)

- ci: 72d3ed840988502fb070fc7f9b024cb21f26b609 verde

Leitura de `gh pr checks` da branch: run 47943872128 é do head 72d3ed84; suíte 1/10 a 10/10, instalação, validações e teto de pulados passam; só `bateria (espera parecer)` fica pendente, que espera este parecer (PARECER-LE-O-CI).

Escopo do diff (436483d2..72d3ed84): `bin/forge-testes` (regex do nome aceita `.Classe.teste`, checagem do id no HEAD), teste novo `tests/test_forge_testes_vermelho_teste.py`, spec nova de mutantes e dois reancoramentos de spec, fragmento de changelog. Nenhum arquivo de controle (`tests/config.json`, `tests/catraca.py`) muda: sem afrouxamento a declarar.

## Critério → teste → resultado
Sem `docs/ux`; as obrigações são as do E1.923 e os ataques do lote G1, nomeados nos comentários do teste.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `M.Classe.teste` roda só esse teste e dá o veredito dele, sem rodar a outra classe | `test_teste_pedido_roda_so_ele_e_da_o_veredito_dele` | um teste só, prazo | passou; prova no vermelho |
| teste ausente no HEAD sai rc 2, sem veredito, nunca verde | `test_teste_que_nao_existe_fica_sem_veredito_com_o_nome_pedido` | nome válido que não existe | passou; prova no vermelho |
| dois testes da mesma classe, um veredito cada | `test_dois_testes_da_mesma_classe_tem_um_veredito_cada` | lista com 2 nomes | passou; prova no vermelho |
| `M.Classe` e módulo inteiro iguais a antes | `test_classe_e_modulo_inteiro_seguem_como_hoje` + classe `Vermelho` de `tests/test_testes_tocados.py` (40 testes) | regressão | passou (guarda, passa na base) |
| nome fora da forma (`t;rm`, `/`, `..`, partes a mais, classe no lugar do teste) recusado no uso, sem cópia nem log | `test_nome_de_teste_fora_da_forma_e_recusado_antes_de_rodar` | metacaractere, caminho, forma | passou (guarda, passa na base) |

Entrada de shell e de caminho: o nome vindo de `--modulos` passa por `NOME_DE_MODULO.fullmatch` (só `[A-Za-z0-9_]` e pontos) antes de qualquer uso; `bin/forge-testes` não tem `shell=True` nem `os.system`; o nome só chega ao `loadTestsFromName` e ao arquivo em `tests/` derivado do módulo (sem `/` nem `..` na forma). Nunca sai verde sem rodar: nome ausente no HEAD vira "sem veredito" (rc 2).

## Vermelho antes do verde (`forge-testes --vermelho 436483d2f3c8f34708bebe11d472350b9a1582df --modulos test_forge_testes_vermelho_teste`, rc 0)
```
vermelho: base=436483d2f3c8 head=72d3ed840988 módulos=test_forge_testes_vermelho_teste (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-testes-vermelho-teste.md
...test_classe_e_modulo_inteiro_seguem_como_hoje · H=ok · B=ok · não prova (passa na base)
...test_dois_testes_da_mesma_classe_tem_um_veredito_cada · H=ok · B=falha · prova (asserção)
...test_nome_de_teste_fora_da_forma_e_recusado_antes_de_rodar · H=ok · B=ok · não prova (passa na base)
...test_teste_pedido_roda_so_ele_e_da_o_veredito_dele · H=ok · B=falha · prova (asserção)
...test_teste_que_nao_existe_fica_sem_veredito_com_o_nome_pedido · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=3
```
Os 2 que passam na base guardam o que já valia (regressão e recusa); não alegam vermelho.

## Mutação no diff
`bin/forge-mutante --cobertura --base 436483d2…`: a guarda mudada em `bin/forge-testes:1166` está `coberta` por duas trocas declaradas; as duas specs reancoradas aparecem como "spec editada".

Rodadas com `FORGE_SUITE_PROCS=1`, uma spec por chamada (specs de pedidos diferentes não se juntam):
- `tests/mutantes/v049-testes-vermelho-teste.json`: 5 de 5 mortos (`bin/forge-testes:152`, `:152`, `:153`, `:1166`, `:1166`); rc 0.
- `tests/mutantes/v048-vermelho-por-classe.json`: 5 de 5 mortos, com a troca da primeira reancorada; rc 0.
- `tests/mutantes/vermelho-tests-evals.json`: 11 de 11 mortos, com a troca da primeira reancorada; rc 0.

Os dois reancoramentos só atualizam o trecho `de` ao texto novo da regex e mantêm o `para` equivalente sem o ramo novo: a troca segue provando a guarda de classe e de pacote.

## Testes rodados à mão
`python3 -m unittest tests.test_forge_testes_vermelho_teste`: 5 testes, OK. `python3 -m unittest tests.test_testes_tocados.Vermelho`: 40 testes, OK. A suíte inteira fica no CI.
