---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: 01400bf897864a2c266d918213de1c4ae4bd0598
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4344), PR 1904, o curinga que abrevia o nome da ferramenta segue o papel

## Rodada 2 (E1.4344, head 01400bf8)
Escopo: o que mudou desde `3a7baabc`, fora o que veio da `develop` (merge de `e1f7809d`): os commits `632343ba` e `01400bf8`. No hook, `glob_casa` passa a usar o `fnmatch` da biblioteca padrão, com o padrão preparado por `curinga_preparado`; mais o teste, 4 specs de mutantes e o fragmento do changelog. Revisor: instância que não é a autora.

- ci: 01400bf897864a2c266d918213de1c4ae4bd0598 verde
  - Run 52410572201: suíte 1 a 10 no 3.12, teto de pulados, verificações longas, passos, instalação e os 6 jobs de mutação, todos `pass`. `bateria` espera o parecer e `catraca` espera o rótulo.
- Teste do diff, nesta cópia: `python3 -m unittest tests.test_conformidade_abrir_pr_papel` dá `Ran 9 tests`, `OK`.

### O que o brief pediu
- **A função nova decide igual à da `develop`:** sim, por execução. Comparei as duas nos 20 pares do teste, em 335922 pares curtos (todo padrão de até 6 caracteres com colchete, `!`, `*`, `?` e letra, contra 6 nomes) e em 200000 pares sorteados sobre os nomes que o hook compara de fato: 0 diferenças nos três grupos.
- **As duas condições apagadas não protegiam mais nada:** sim. `c == "*"` e `c == "?"` só traduziam o curinga para expressão regular, papel que passou ao `fnmatch.translate`. As guardas do asterisco, da interrogação e do nome inteiro seguem com mutante em `tests/mutantes/v047-destino-opaco-5.json` e `-6.json`.
- **A exceção à `R-QA` no título cobre só as duas condições:** sim. A anotação da catraca (run 52411641107) acusa na `R-QA` só duas guardas, `hooks/conformidade.py:749(base)`, `c == '?'` e `c == '*'`, as mesmas que o dono autorizou em 28/12 20:43, só para este PR. A `R-CONFORMIDADE` do título vem de o arquivo ser um controle, não de outra guarda.
- **Suíte e mutação no head:** verdes. As specs `v049-abrir-pr-papel-5.json` e `-6.json` (curinga longo, colchete que não fecha, preparo único) e `v047-destino-opaco-5.json` e `-6.json` terminaram em `success` no passo que reprova o sobrevivente. Li o estado dos jobs, dos passos e as anotações, não o texto dos logs.
- **Leitura:** o preparo fica num cache de 64 padrões e só depende do texto do padrão, então não guarda decisão de uma linha para outra. O teste de custo mede CPU, não relógio.
- **Tamanho:** o hook soma 18 linhas novas no PR inteiro (`R-REVIEW`, H1).

afrouxamento real: não. O casamento decide igual ao de antes nos pares comparados, a condição que leva à conferência só ficou mais larga, e a política `pr_criar`, a mensagem, `hooks/conformidade.json`, `tests/config.json` e o teto de custo não mudaram. O rótulo é pedido porque o arquivo é um controle e pela exceção declarada à `R-QA`.

### Pendência de texto, sem commit
- O corpo do PR ainda diz que a exceção à `R-QA` "ainda não foi dada". Ela foi, e o texto deve ser atualizado antes do merge.

## Rodada 1 (E1.4285, head 3a7baabc)
Aprovado, com um achado recomendado: a lista do shell que começa por um curinga que casa com o nome da ferramenta passa a ser recusada, e o PR não dizia. Resolvido: o corpo do PR declara o caso e o contorno. O texto completo da rodada está no commit `e3205a53`.

## Parecer
Aprovado no head 01400bf8, sem achados. A ordem de entrada na `develop`, depois da E1.4311, segue a do pedido.
