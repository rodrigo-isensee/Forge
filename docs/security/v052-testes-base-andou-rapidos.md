---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-base-andou-rapidos
commit: ab7034e41bbb1759470f4414d796bb5067101279
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, E900.1801 (PR 2100)

Aprovado, sem achados. O diff muda um arquivo de teste e a entrada do changelog; o `forge-fechar` não foi tocado.

Gatilhos: controles do Forge (testes das travas do `forge-fechar`)

- ci: ab7034e41bbb1759470f4414d796bb5067101279 verde
- afrouxamento real: não. Nenhum teste nem asserção saiu. As duas asserções de registro vazio são de rodadas `--dry-run`, que seguem com o git falso, e ele anota as ações de limpeza (S1). As outras asserções sobre o registro olham só o `gh` e o `forge-check`, cujos falsos não mudaram.

## Achados

## Sondas
- S1 · nas duas rodadas `--dry-run`, apagar a branch local e a remota pelo mesmo `git` da rodada, logo depois dela · espera: as duas ações no registro · obtido: as duas anotadas, nos dois testes
- S2 · seis testes, com o `origin` e as refs da cópia de revisão lidos antes e depois de cada rodada · espera: `origin` dentro da pasta descartável e refs iguais · obtido: assim nos seis
- S3 · arquivo que arma o git falso criado no meio da rodada, nos mesmos seis testes · espera: só em rodada que já estava com o falso · obtido: dois casos, ambos já com o falso

## Detalhe dos achados
**Isolamento.** O git falso nunca isolou nada: fora das falhas armadas, ele repassa a chamada ao git real (`tests/test_fechar.py:268`). O isolamento vem da pasta temporária, do `HOME` e da config global dentro dela, e do `origin` que é uma pasta local (`tests/test_fechar.py`, `AmbienteFechar.setUp`). Nada disso muda, e o git que passa a rodar direto é o mesmo que o falso chamava.

**Registro.** O git falso só anota a remoção de worktree, o `branch -D` e o `push --delete`. Fora do `--dry-run`, nenhum teste do arquivo lê essas linhas.

**Armar no meio da rodada.** A lista de arquivos sai do texto dos dois falsos, e `topo_apos_merge` entra à mão, porque o `gh` falso o copia para `develop_no_servidor`. Lidos os outros arquivos que o `gh` falso escreve, nenhum mais arma o git nos testes deste módulo.

**Quem reaproveita.** `tests/test_fechar_rotulo_perdido.py` e `tests/test_fechar_1c_branch_aberta.py` copiam o método sem herdar a classe e seguem com o falso; `tests/test_fechar_trava_pr.py` usa só `base_anda`. O teste que chama o script sem passar por `fechar` também segue com o falso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Lidos o diff inteiro desde `d51e6804`, o arquivo de teste e o ambiente comum. Rodados aqui só os seis testes das sondas, em repositório descartável; a suíte ficou com o CI, e a prova da mutação é do QA.
