---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-classe-promocao-sha
commit: 04e2250080a13739f1a8f487e3567e834032264f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 CLASSE-PROMOCAO-POR-SHA (PR 1308, E1.909)

- ci: 04e2250080a13739f1a8f487e3567e834032264f verde

## Escopo testado
Diff do head contra a develop: `promocao` em `bin/forge-check` tira o prefixo da base por `BASE_SEM_PREFIXO` e decide por `.get(nome, ())`; teste novo em `tests/test_promocao_por_marca.py`; spec nova de mutantes; o mutante da guarda de base em `tests/mutantes/lote-l08-e7b.json` realinhado à variável nova. O único chamador (`pr_da_cli`, linha 1825) já passava o nome sem `origin/`; a saída do `forge-check pr` não muda. A exigência de o head ser a ponta da integração anterior (`ponta_da_integracao`) ficou intocada: sem o prefixo, a base só escolhe a lista de integrações anteriores.

## Critério → teste → resultado
| Critério (ataque da seção B2) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 1 e 2: `origin/homolog`, `refs/remotes/origin/main`, `refs/heads/*`, `origin/main` valem como nome nu | `test_base_com_prefixo_vale_como_o_nome_nu_e_sha_vazia_ou_opcao_nao` | prefixo aceito | passou (cai na base: vermelho visto) |
| 3: base por sha de 40 caracteres | mesmo teste | sha | passou |
| 4: `None` e vazia | mesmo teste | vazio | passou |
| 5: branch de trabalho com base prefixada | mesmo teste e `test_branch_mesclada_na_develop_nao_vira_promocao` | head fora da ponta | passou |
| 6: base com `-` e `--upload-pack=x` | mesmo teste, com espião no `git` (nenhuma chamada recebe a base) | opção | passou |
| Dispensa da conferência só na leva promovida | `tests.test_forge.ConferenciaPresaAoHead` (11 testes) | promoção falsa | passou |

Sondas extras de normalização (leitura do código): a substituição é uma só, então `origin/origin/main`, `refs/heads/origin/main` e `origin/develop` não viram `main` nem `homolog` e seguem item. Não achei promoção falsa aberta.

## Provas
- Testes do delta, um módulo por vez, `FORGE_SUITE_PROCS=1`: `tests.test_promocao_por_marca` 7 testes OK; `tests.test_forge.ConferenciaPresaAoHead` 11 testes OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho d288abf360d68dc97dab4347fad2c58fde43e44f --modulos test_promocao_por_marca`: `test_base_com_prefixo_vale_como_o_nome_nu_e_sha_vazia_ou_opcao_nao · H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=6; prova (asserção)=1. Os 6 que passam na base são anteriores ao diff.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-classe-promocao-sha.json`: a troca de `base or ""` por `base` morreu por erro do teste declarado (controle verde: `(erro) o teste declarado deu erro sob o mutante e passa sem ele`); a troca de `nome` por `base` no `.get` (linha 1885) morreu. Cobertura (`--cobertura --base d288abf3`): `coberta · bin/forge-check:1884`; `spec editada · tests/mutantes/lote-l08-e7b.json`.
- Spec realinhada: `bin/forge-mutante tests/mutantes/lote-l08-e7b.json`, rc=0: a guarda de base de promoção (linha 1885) morreu, as demais da spec morreram e o equivalente declarado segue equivalente.
