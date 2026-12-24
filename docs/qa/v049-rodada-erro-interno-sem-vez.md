---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-rodada-erro-interno-sem-vez
commit: a30c37d8796b1c2b6815ba4b82148a79551d9e13
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (erro interno no `--rodada` do pesado sai sem a vez, PR 1706)

Etapa E1.3740, revalidação do que mudou de 1ce318e82b7e7988944d1237d30e9b2aa1ef34db até a30c37d8796b1c2b6815ba4b82148a79551d9e13: `hooks/pesado.py`, `tests/test_hooks_pesado.py` e as duas specs do pedido.

Aprovado. O A1 da rodada anterior fechou. Fica um recomendado sobre o teste novo.

- ci: a30c37d8796b1c2b6815ba4b82148a79551d9e13 verde
`gh pr checks 1706` (run 51534647681): suíte 10/10, instalação, mutação das três specs do diff e catraca passam; só `bateria (espera parecer)` pendente.

## Achados
- A2 (recomendado) tests/test_hooks_pesado.py:237 · O erro "de outra classe" depende da pilha: no Python 3.14 com `ulimit -s unlimited`, o JSON aninhado dá JSONDecodeError e o teste falha sem defeito no hook. No CI (3.12) passa. Montar um erro que não dependa do ambiente.

## O A1 fechou?
Sim. A linha que define o que conta como erro interno (`hooks/pesado.py:593`) tem agora mutante, o estreitamento para `(ValueError, OSError)`, e um teste que monta um RecursionError, que não é nenhum dos dois. O `KeyError` era só exemplo; o `RecursionError` serve ao mesmo fim e vem de um arquivo real, sem falsear o hook.

O teste passa no 1ce318e82, como o autor declarou, porque o código já estava certo. Contra a base do PR ele cai.

## Vermelho antes do verde
`bin/forge-testes --vermelho <base> --modulos test_hooks_pesado`, linhas da classe (sem o prefixo `tests.test_hooks_pesado.ErroInternoNaRodada.`):

```
vermelho: base=1ce318e82b7e head=a30c37d8796b
test_erro_de_outra_classe_tambem_sai_sem_vez · H=ok · B=ok · não prova (passa na base)
test_registro_que_nao_termina_nao_segura_a_rodada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=24; prova (asserção)=1

vermelho: base=5b9de9bec049 head=a30c37d8796b
test_erro_de_outra_classe_tambem_sai_sem_vez · H=ok · B=falha · prova (asserção)
test_registro_que_nao_termina_nao_segura_a_rodada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=19; prova (asserção)=6
```

No head, `python3 -m unittest -v tests.test_hooks_pesado.ErroInternoNaRodada` (Python 3.14.4, pilha de 8 MB): `Ran 8 tests`, `OK`.

## Os mutantes do delta morrem no CI deste head, pelo teste certo?
Sim. Log dos três jobs de mutação do run 51534647681, com `base=5b9de9bec049b4c2dbe1da91ad17ba3533bfb911`:

- `tests/mutantes/v049-rodada-erro-interno-sem-vez-2.json`: 2 de 2 `morreu`. O da captura (`hooks/pesado.py:593`) lista só o teste do erro de outra classe; o do vigia (linha 594) lista só o teste do registro que não termina. Nenhum saiu marcado `(erro)`, então a morte é por asserção.
- `tests/mutantes/v049-rodada-erro-interno-sem-vez.json`: 8 de 8 `morreu`, inclusive o do registro da causa, cujo trecho acompanha a linha nova.
- `tests/mutantes/v048-remover-trava-pesado.json`: 3 de 3 `morreu`.

Não rodei mutação aqui: tentei a spec nova com `--log`, e o `forge-mutante` recusou pela carga da máquina (CPU estrangulada no cgroup). A prova é a do CI.

`bin/forge-mutante --conferir --base 5b9de9bec049`: o trecho de cada spec do diff está no lugar. `--cobertura`, mesma base: as condições das linhas 582, 583 e 613 têm mutante; as linhas 593 e 594, que a cobertura não lê, estão na spec nova.

## Há afrouxamento real?
Não. O registro do erro passa a ter prazo (`registrar_sob_vigia`, como no `executar`). Se o vigia o corta, falta a linha no `erros.log`, mas o aviso sai e a saída continua 4. A captura não mudou, o hook comum segue liberando e `hooks/_comum.py` não muda. Na spec do pedido mudou um trecho, sem trocar guarda nem teste.

## Obrigação → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Erro interno no `--rodada` não sai 0 | `test_erro_no_meio_da_rodada_sai_sem_vez` | erro antes da vez | passou |
| Vale para qualquer classe de erro | `test_erro_de_outra_classe_tambem_sai_sem_vez` | fora de `ValueError` e `OSError` | passou (ver A2) |
| Registro que não termina não segura a rodada | `test_registro_que_nao_termina_nao_segura_a_rodada` | `erros.log` FIFO sem leitor | passou |
| O cliente lê "sem_vez" | `test_o_cliente_le_o_erro_como_sem_vez` | dois clientes | passou |
| Aviso que não grava não libera | `test_aviso_que_nao_grava_nao_devolve_o_erro_ao_executar` | stderr cheio | passou |
| Contrato incompleto falha antes da vez | `test_contrato_sem_uma_saida_falha_antes_de_pedir_a_vez` | cada uma das três saídas | passou |
| Hook comum segue liberando | `test_o_hook_comum_com_o_mesmo_erro_segue_liberando` | fora do `--rodada` | passou |

Acessibilidade e E2E de tela não se aplicam. O restante do PR segue como conferido na E1.3724.
