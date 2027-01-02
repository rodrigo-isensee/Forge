---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-base-andou-rapidos
commit: ab7034e41bbb1759470f4414d796bb5067101279
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2100 (E900.1722, parecer da E900.1800)

## Parecer
Aprovado, sem achado. O diff muda só o atalho `fechar` de `tests/test_fechar_base_andou.py` e acrescenta o fragmento do changelog.

afrouxamento real: não. Nenhum teste nem asserção entrou, saiu ou mudou: as linhas com `def test_` ou `self.assert` são 196 na base e 196 no head. Nenhum código fora de `tests/` muda.

### Qual git cada rodada usa
- Sem arquivo que arme o falso, a rodada usa o git real. A lista sai do texto dos dois scripts falsos e traz todos os arquivos que os testes deste módulo gravam para armar o git. O prefixo `falha_` pega também os do `gh`: nesse caso o falso fica, que é o lado seguro.
- O único arquivo que o `gh` falso transforma em armação no meio da rodada é `topo_apos_merge`, posto à mão na lista. O `ls_ref_falha`, quando criado durante a rodada, nasce do próprio falso, já armado por `falha_apos_envio`.
- As duas asserções de registro vazio (`chamadas() == []`) estão em rodadas `--dry-run` e seguem com o falso, que anota o git. As outras leituras do registro filtram só linhas do `gh` e do `forge-check`, cujos falsos não mudaram.
- `test_fechar_1c_branch_aberta` e `test_fechar_rotulo_perdido` copiam o método sem herdar a classe e seguem com o falso. `test_fechar_trava_pr` usa só o `base_anda`; o `fechar` dele é o de `test_fechar`, que não mudou.

### Provas
- Sonda que anota o git de cada rodada, sem mudar o arquivo revisado: 10 testes, 6 deste módulo e 4 das duas cópias, `OK`. Falso nas rodadas `--dry-run`, nas armadas e em todas as das cópias; real na rodada sem armação.
- A mutação é prova do QA e rodou à parte, no CI (rodada 53245236415); não a refiz aqui.

- ci: ab7034e41bbb1759470f4414d796bb5067101279 verde
