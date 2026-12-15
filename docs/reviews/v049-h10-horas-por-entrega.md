---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-h10-horas-por-entrega
commit: 7da0411d0db5a3d7f06da8ed42aa91853203d80b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2235, PR 1494, H10-ENTREGA-GRANDE-EM-PARTES), revalidação

## Achados
- A1 (recomendado) bin/forge_voltas.py:7 · a docstring do módulo lista as chaves do ctx e não traz COLUNAS_NA_DEVELOP nem tempo_ativo, que horas_da_entrega lê; acrescentar no item da ligação ao ctx_das_voltas.
- A2 (recomendado) bin/forge_voltas.py:189 · parte só com linhas de registro (para em NAO_MOVIMENTO) sai parte-aberta, e não parte-sem-movimento; segue nao-medido (sem número falso), só o motivo engana. Sonda: ent-p1 só com uma nota dá nao-medido:parte-aberta:ENT-P1.

## Sondas

## Parecer
Aprovado. Revalidação só do delta 122a0aac..7da0411d, lido pelo `forge-check parecer delta docs/reviews/v049-h10-horas-por-entrega.md` (revalida: sim, bin/forge_voltas.py mudou): e79c704b (código) e 7da0411d (teste e spec); o resto do delta são os pareceres de review, segurança e QA. Os dois achados acima vêm da rodada anterior, sem mudança; nenhum achado novo.

- Parte fora de 1..9 (A1 da segurança), bin/forge_voltas.py:177-180: `cara_de_parte` casa `<mae>-p<dígitos>` pelo ID inteiro (fullmatch, mãe escapada), e a que o padrão 1..9 recusa (P0, P01, P10) derruba todos os campos com `nao-medido:parte-fora-do-padrao:<MAE>-P<n>`, antes do cálculo. A escolha é determinística (movs ordenados). Sondas minhas, todas medem normal: `ent-p1x`, `ent2-p10` e `ent-p1-p10` não derrubam a entrega ENT.
- Parte só com a chegada (A2 da segurança), bin/forge_voltas.py:194: trecho cortado de um movimento só dá `ativos[n] = None`, e o esforço sai `nao-medido:sem-tempo-ativo:<parte>` pelo caminho que já existia; parede e fases seguem. O teste 8 mudou de nome e de esperado pela mesma regra (o esforço deixa de somar 0), coerente com o desenho (sem dado, nunca 0).
- Docstring de horas_da_entrega atualizada com os dois motivos.
- Guardas do diff: as linhas 178, 179 e 194 têm mutante na spec nova tests/mutantes/v049-h10-horas-por-entrega-2.json (cinco mutantes, dentro do teto de 8), cada um com teste de comportamento do ramo de falha (test_s1, test_s2, test_4 e test_8); a spec antiga só troca o nome do teste 8.
- Tamanho (H1): o item soma cerca de 53 linhas de código, um comportamento.
- Testes: `python3 -m unittest tests.test_voltas_entrega` com o ambiente limpo: 15 OK. A rodada local do forge-mutante recusou pela carga da máquina (load1/nproc 1.00, teto 0.75); cito os checks `mutação (specs do diff)` das duas specs, verdes no CI do head.
- Commits: 2, Conventional Commits em português.

- ci: 7da0411d0db5a3d7f06da8ed42aa91853203d80b verde
gh pr checks 1494: tudo pass, incluso instalação, suíte 10/10 e mutação das duas specs do diff; só `bateria (espera parecer)` pendente, que espera este parecer.
