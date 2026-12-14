---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-promover-contrato-zero
commit: c5f0ad2e84283ff78356bee78de2666a02d5c739
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2128, PR 1481, rodada 1)

Gatilhos: caminho da promoção develop para homolog (R-FLUXO), conferência de pareceres antes da homologação (R-REVIEW, R-SEGURANCA).

## Achados
- A1 (recomendado) scripts/promover-homolog.py:89 · não explorável: a mesma saída já existe apagando o arquivo ou renomeando-o para `_*.md`, que o promover nunca contou. Família do A1 do review: `Parecer: reprovado` (maiúscula) e `contrato` repetido (1 e depois 0) também saem da conta, e o leitor do forge-check acusa erro de frontmatter nos dois.

## Sondas

## Detalhe dos achados
Escopo lido: `git diff 26cb48a8 c5f0ad2e` (4 arquivos, +86); o código muda só em `scripts/promover-homolog.py:133`, um `elif` em `conferir_pareceres`. O merge c5f0ad2e traz a develop sem conflito.

Perguntas do brief:
- **Reprovado passando à homologação pelo novo ramo:** não. O ramo exige `contrato` igual a `0` e a ausência da chave `parecer`; com `parecer: reprovado` ou vazio o documento segue contado e a promoção para (`tests/test_promover_homolog.py`, teste do parecer não aprovado com `contrato: 0`). Um documento sem a chave não carrega veredito que o promover pudesse ler.
- **Forjar `contrato: 0` para fugir da conta:** quem escreve na pasta do portão pode, mas só tirando a chave `parecer`, e isso equivale a apagar o veredito. O promover lê o estado final do diff com `--diff-filter=AM` e ignora `_*.md` (`scripts/promover-homolog.py:124-126`): apagar ou renomear o reprovado sempre escapou dele. O ramo novo não abre caminho que já não existisse; o portão de verdade do veredito segue no PR para a develop (a catraca e o `forge-check pr`).
- **Afrouxamento:** o comportamento que sai é um bloqueio indevido (o documento anterior ao contrato, que o `forge-check` já ignora, parava a promoção). O que resta é mais estrito que o `forge-check`, que ignora todo `contrato: 0` mesmo com `parecer`. A catraca do PR passou sem pedir o rótulo de afrouxamento.

A1, detalhe: sonda local com o `frontmatter()` do promover e o `validar_documento` do `forge-check` lado a lado. Divergem só onde o promover tira da conta e o `forge-check` acusa erro: chave indentada (o A1 do review), chave `Parecer` com maiúscula e `contrato` repetido. Chave `parecer` indentada, com espaço antes dos dois-pontos, ou separada por separador de linha Unicode segue contada (mais estrito). Severidade baixa; caminho de ataque: autor com escrita na pasta do portão grava o documento malformado; ganho nenhum além do que apagar o arquivo já dá. Correção mínima: no ramo fora da conta, aceitar só frontmatter sem erro pelo leitor do `forge-check` (chave casando o padrão minúsculo do início da linha, sem chave repetida). Esforço P. Dono: `tech-lead` (autor do E1.1685), no mesmo cartão do A1 do review.

Cartão fora do delta (não bloqueia este PR): a catraca (`tests/catraca.py`, `pareceres_que_nao_aprovam`) e o `forge-check pr` usam o `validar_documento`, que devolve nada para `contrato: 0` (`bin/forge-check:313`); um parecer reprovado regravado com `contrato: 0` sai do "último parecer do tipo" no portão da develop. O E16.6 já trata isso no Desde da conferência; vale levar o mesmo critério ao portão do PR (parecer com `contrato: 0` novo no delta da branch vira violação).

Testes: os 4 novos de `tests/test_promover_homolog.py` cobrem o feliz, o reprovado e o vazio com `contrato: 0`, as formas inexatas (`00`, `0 x`, `Contrato: 0`, só no corpo) e o `.txt` e `_*.md`; rodei `python3 -m unittest tests.test_promover_homolog.Pareceres` na cópia de revisão: 10 testes OK. Os mutantes de `tests/mutantes/v049-promover-contrato-zero.json` atacam a guarda da linha 133 (tirar a condição do `parecer`, aceitar prefixo, desligar o ramo); não os reexecutei, o review registra os três mortos.

- ci: c5f0ad2e84283ff78356bee78de2666a02d5c739 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sonda local de parser, sem rede. R-CUSTO: nada pago. R-NEUTRO: nada de projeto no delta.
