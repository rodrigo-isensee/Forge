---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-espera-amarela
commit: d08b96aa8d57ad4eecca2c414ce5efd441a0396f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1031, PARECERES-ESPERA-AMARELA, E14.563, volta 1)

Delta lido (`forge-check parecer delta`): `3d77cc5c..d08b96aa`; no domínio tests/catraca.py (`volta_do_autor`, linhas 2145-2166) e tests/test_catraca.py (E5 ajustado, testes 4951, 4962, 4979); fora do domínio, mas lidos por serem controle: tests/test_reval_delta.py (lista `_NOME`) e os dois JSON de mutantes.

- ci: d08b96aa8d57ad4eecca2c414ce5efd441a0396f verde

## Gatilhos
Gatilhos: controle do Forge (portão de merge: check exigido `bateria` via `--modo pareceres` da catraca).

## Achados
- A3 (recomendado) tests/catraca.py:2162 · o diff líquido `sha..topo` inclui o que veio da base: commit e revert do autor num arquivo que a base também mudou ainda saem espera (S2 no detalhe); cruzar também com `git diff --name-only -z <base> <topo>`, com teste.

## Detalhe dos achados
Achados anteriores:
- A1 (bloqueante): corrigido. `_NOME["tests/test_catraca.py"]` passou de 1 para 2 (tests/test_reval_delta.py:118) e o README.md segue sintético, só no teste de volta de texto; a guarda passou no CI do head (run 46305296886, todas as partes da suíte verdes).
- A2 (recomendado): corrigido no caso provado. tests/catraca.py:2162-2166 exige que o nome do `log` também esteja no `git diff --name-only -z <sha> <topo>`; a falha do `diff` devolve False (vermelho), provada por `test_volta_do_autor_com_diff_que_falha_e_defeito` (tests/test_catraca.py:4979). A sonda S1 da 1ª rodada virou `test_reprovado_com_commit_e_o_revert_dele_sai_1` (4951, rc 1, sem "catraca: espera") e o caso com outro arquivo mudado depois sai 3 (4962).

Foco pedido (nenhum caminho novo deixa reprovado do head revisado sair amarelo): a mudança só acrescenta uma conjunção (`desatualiza(n) and n in mudados`) e mais um ponto de falha que devolve False; logo só pode trocar True por False, nunca o contrário. `commit:` igual ao head continua com `sha..topo` vazio e `any()` False; o `-z` nos dois comandos dispensa a citação de nomes, e o `strip("\n")` só pode tirar um nome do conjunto (falha fechada). Renomeação: `log` e `diff` mostram ambos o nome novo.

A3. Evidência: tests/catraca.py:2162 e a sonda S2 (repo novo: develop com hooks/x.py=1; pr: commit R que muda hooks/y.py, commit hooks/x.py=2, `git revert HEAD`; na develop hooks/x.py=9; `git merge develop` no pr; `volta_do_autor(repo, fc, "ped", R, "HEAD", "develop")` · espera: False (o autor não deixou mudança líquida; só a base mudou x.py, e só merge da base sai 1) · obtido: True; também True com base `HEAD^2`). Caminho: o autor faz commit e revert num arquivo que a develop mudou no mesmo período; no CI o topo é o merge do PR, então o `diff` traz tudo o que a develop mudou. O reprovado sai amarelo em vez de vermelho. Não libera o merge (espera segue pendente e exige parecer novo) e não é caminho novo (antes do delta o par commit e revert sozinho já saía amarelo); é o resíduo do A2. Severidade baixa. Correção mínima: exigir também `n` em `git diff --name-only -z <base> <topo>` (o arquivo cujo conteúdo no head é o da base não é mudança do autor; a mudança real do autor sobre arquivo que a base também tocou continua diferente das duas pontas), falha do `diff` devolve False, com um teste do caso S2 saindo rc 1. Esforço P. Dono: forge:tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado localmente: `python3 -m unittest tests.test_catraca.EsperaNaoEVermelho` (41 testes, OK) e a sonda S2. Varreduras de segredo e dependência não se aplicam ao delta (código de teste e controle em biblioteca padrão, sem dependência nova).
