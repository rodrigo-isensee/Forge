---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-contador-develop-atual
commit: 4ef246e06962dac3df8757fde7c80033cb5f41ef
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: contador pela develop do origin (v048 E14.25, volta 1)

Esta volta revê só o delta `c82fac2c..4ef246e0`. A rodada anterior está no git, em `7c48ff99`. Pelo `forge-check parecer delta`, só `bin/forge-contador` cai no domínio. Os testes, a spec de mutante e o `docs/indice-forge.md` ficam fora dele, mas eu os li por causa das sondas e do mutante. Revisão estática e local. As sondas rodaram só em repositórios em `/tmp/claude-0/sondas-sec36/`, sem rede externa.

Gatilhos: endpoint externo (o `ls-remote` e o `fetch` ao `origin` em `bin/forge-contador:41` e `:50`), no contador cujo número vai para a promoção.

## Delta lido
- `bin/forge-contador:41`-`47`: a saída do `ls-remote` agora é lida linha a linha. Só vale a linha cujo nome, depois do `\t`, é exatamente `refs/heads/develop` (`:45`). Sem essa linha, o contador lança `Erro` (rc 2, sem número, `:46`-`47`). É a correção mínima pedida em A1, sem nada a mais. O `fetch` (`:50`) não mudou. Ele só traz o commit, e o sha usado continua sendo o do `ls-remote`. Se o fetch trouxesse outra coisa, o `git show <sha>` falharia e o contador sairia 2, ou seja, falha fechada.
- Docstring (`:2`) e `docs/indice-forge.md`: "Lê a rede e pode buscar a develop do origin". Isso fecha a nota da rodada 1 de que "só leitura" não descrevia o fetch.
- `tests/test_forge_contador.py:220`: o remoto bare chama `remoto_sem_manutencao`. É só configuração de teste, num repositório temporário.
- `bin/forge_estado.py:166`: o corte em 160 não mudou. O teste novo `tests/test_forge_status_estado.py:158` e o mutante M14 o fixam.

Sondas refeitas no head `4ef246e0` com o script `/tmp/claude-0/sondas-sec36/s.sh` (origin bare, a develop real com plugin.json 0.1.0, ramo órfão com 5.0.8; o `ls-remote` lista a isca antes da develop real); S3 é uma variação nova.

## Achados anteriores
- A1 (bloqueante, rodada 1): **resolvido** em `944c6899`. Teste nas linhas `tests/test_forge_contador.py:275` (S1) e `:282` (S2), e mutantes M12 (`endswith`) e M13 (sem o `if not sha`), que morrem.

## Sondas
- S1 · origin com a develop real (`8c4f94864227`) e o ramo órfão `a/refs/heads/develop` (`1d7a03bf5ef9`); `forge-contador` sem --ref num clone · espera: a versão da develop real com o sha dela · obtido: `0.1.1: 1 de 20 (develop do origin em 8c4f94864227)`, rc=0
- S2 · o mesmo origin com a develop renomeada, só as iscas · espera: rc=2 com o motivo, sem número · obtido: `forge-contador: não li a develop do origin; conte por uma ref local com --ref (o origin não tem refs/heads/develop)`, rc=2
- S3 · o origin de S1 com uma isca a mais, `zz/refs/heads/develop`, que vem depois na ordem · espera: a develop real, rc=0 · obtido: `0.1.1: 1 de 20 (develop do origin em 8c4f94864227)`, rc=0

## Evidência
- `python3 -m unittest tests.test_forge_contador tests.test_forge_status_estado` no head: `Ran 61 tests ... OK`.
- `forge-mutante tests/mutantes/v048-contador-develop-atual-2.json --ids M12,M13,M14`: os três mutantes morrem (M12 em `bin/forge-contador:45`, M13 em `:46`, M14 em `bin/forge_estado.py:166`).
- CI do head `4ef246e0` (run 46175259173): verde, salvo `bateria (pareceres)`, que espera os pareceres desta volta. Verdes: as 5 partes da suíte (python 3.12), `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `instalação`, `catraca` e `árvore já provada na develop`.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas usadas: leitura estática, sondas locais com git, os testes do delta e `forge-mutante`. Varredura de segredos e SAST não se aplicam, porque o delta não traz segredo, dependência nem workflow.
