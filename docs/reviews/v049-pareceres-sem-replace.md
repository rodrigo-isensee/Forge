---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-sem-replace
commit: fdbb8c5e7d3841235c0acc6ad0721a25821ba473
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2888, PR 1597, lista fechada sem git replace)

Primeira rodada, diff inteiro contra a `develop` (base 8a6f732d), no head fdbb8c5e. Cartão G2-MITIGACOES-CORTADAS, lote L2: RQ1, RQ3 e RQ4 da M10.2.

## Achados

- A1 (recomendado) docs/adr/0019-parecer-como-status.md:110 · A E3 diz só que sem o arquivo a leitura dorme; o contrato novo (lista presente que não é blob 100644, ou que o ls-tree ou o cat-file não leem, é Recusa, e o git replace não vale) não está na ADR. Uma frase na E3, noutro item, deixa a regra achável fora do código.

## Parecer

Aprovado. Faz o que a E1.2884 pede, sem mais: `--no-replace-objects` no começo de `SEM_CONFIG_DA_COPIA` (vale para todo `git_lido`, também `tem_commit`); em `lista_fechada`, None só com o `ls-tree --full-tree` de rc 0 e saída vazia, ou sem rede e sem o ref local (o mesmo None de antes, porque o `cat-file` sobre ref ausente já falhava); entrada que não casa `100644 blob <sha>\t<caminho>\n` por `re.fullmatch` (lista positiva, igualdade exata, sha1 e sha256), `ls-tree` que falha e `cat-file` que falha depois da entrada provada viram Recusa. O RQ2 fica fora, como manda a D-2 pendente, e o PR o declara.

- RQ4: a assinatura segue `lista_fechada(raiz)`; nenhuma variável, opção ou `except Recusa` novo; os chamadores em `bin/forge-check` não mudam. O teste confere a assinatura e o ramo de Recusa com e sem variáveis no ambiente (o `git_lido` já tira as `GIT_*`).
- Guardas mudadas em `bin/forge_pareceres.py` (24, 404, 407, 409, 413): cada uma tem mutante em `tests/mutantes/v049-pareceres-sem-replace.json` e teste de comportamento do ramo de falha (S1 e S2 com `git replace` real, pasta, ligação simbólica com alvo legível e executável, `ls-tree` e `cat-file` falhos). Os dois mutantes antigos de `tests/mutantes/v0481-f1p2-c2b.json` foram realinhados ao texto novo, sem perder o teste. O job de mutação das duas specs passou no CI do head.
- Tamanho: 15 linhas de código, um comportamento; dentro do H1 e da meta de 100 linhas da etapa.
- Afrouxamento real: não. A mudança só soma Recusa (entrada ilegível deixa de ser dormente) e tira a leitura pelos objetos de troca; o único None novo no texto (sem rede e sem ref local) é o comportamento de antes, agora explícito.
- Rodado por mim: `python3 -m unittest tests.test_forge_pareceres.ListaFechada` com o ambiente limpo, 19 testes, OK. A suíte inteira e os mutantes, pelo CI.
- Commit único, Conventional Commits em português, com o fragmento `changelog.d/v049-pareceres-sem-replace.md` (Corrigido).

- ci: fdbb8c5e7d3841235c0acc6ad0721a25821ba473 verde
run 50410550411: suíte 10/10, instalação, catraca (conferência), mutação das duas specs do diff e teto de pulados verdes; pendentes só bateria e catraca, que esperam o parecer e o rótulo.
