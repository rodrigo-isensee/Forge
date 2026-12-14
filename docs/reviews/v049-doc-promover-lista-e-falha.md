---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-doc-promover-lista-e-falha
commit: 3a14495b6ed0308d5c07ee62e012830565794977
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049

## Sondas

## Parecer
Aprovado (E1.2096, PR 1474, 1.ª rodada, base ae04ec12, 2 commits). O diff corrige o item "Promoção pela marca" de `docs/fechamento-integrador.md:108` (a lista do aviso de controle é a `PROTEGIDOS` inteira da catraca, e o aviso de quando a leitura do diff falha), reescreve o teste em `tests/test_docs_metodo_merge.py:39` para conferir as duas frases e a mensagem do `bin/forge-fechar`, e traz o fragmento `changelog.d/v049-doc-promover-lista-e-falha.md`. Fecha os dois recomendados do review anterior (`docs/reviews/v049-doc-aviso-promover-dryrun.md`, A1 e A2). Script sem mudança.

Conferência da frase contra `bin/forge-fechar`:
- `avisar_controle` (linha 2149) carrega a catraca conferida (`carregar` com o blob) e filtra o diff por `c.PROTEGIDOS`, sem cópia da lista: bate com "a `PROTEGIDOS` inteira da catraca, lida de `tests/catraca.py` conferido, não só esse arquivo".
- Leitura que falha (código do `git diff` diferente de 0 ou o Python que sai com erro) cai no `echo` da linha 2161, que começa por `aviso: não consegui conferir se o diff toca caminho de controle da catraca` e segue com ` (tests/catraca.py).`; a doc cita o trecho até "catraca", como o cartão pede, e o teste afirma `aviso: <frase>` no script, então mudar a frase lá deixa o teste vermelho. Nenhum dos ramos muda o código de saída: bate.

Os dois arquivos fora do Entregar cabem no item:
- `tests/mutantes/v049-doc-aviso-promover-dryrun.json`: a spec anterior tem como `de` a frase que este item reescreve; sem o alinhamento, o trecho some do guia e o `forge-mutante --conferir --base` acusaria a spec (AR-12). É consequência direta da mudança de texto, sem afrouxar: o mutante continua a apagar a frase inteira e continua morto.
- `tests/mutantes/v049-doc-promover-lista-e-falha.json`: a declaração dos mutantes das frases novas do guia e da mensagem do script, o que `R-REVIEW` e a skill `qa-testing` pedem para a guarda nova. São 36 linhas de teste, fora do teto H1.

Teste e mutantes: o teste novo é vermelho na base (cópia com o guia e o script de ae04ec12: `AssertionError: 'a `PROTEGIDOS` inteira da catraca' not found`) e verde no head (`tests.test_docs_metodo_merge`, 4 testes OK). O `bin/forge-mutante` recusou pela carga da máquina, sem executar; apliquei à mão as quatro trocas das duas specs (Python, restauração pelo conteúdo em memória, árvore limpa depois): as quatro morrem, cada `de` com uma ocorrência só. `forge-mutante --cobertura --base ae04ec12` rc 0 e `--conferir --base ae04ec12` "o trecho de cada spec do diff está no lugar". As asserções que saíram do teste (`avisa`, `catraca` e o nome `avisar_controle`) eram cobertas pela frase maior ou trocadas pela frase da mensagem, mais forte: o teste não afrouxa.

Tamanho: 0 linha de código fora testes e documentação, um comportamento, dentro do H1. Commits em Conventional Commits, em português, com a atribuição. R-FLUXO e R-REVIEW seguidas; nada de R-NEUTRO no diff; PR em rascunho até os pareceres.

- ci: 3a14495b6ed0308d5c07ee62e012830565794977 verde
checks do PR 1474 no commit concluídos e verdes (run 49242433488, success), fora `bateria (espera parecer)`, que espera este parecer.
- suíte: rc=0 módulos=tests.test_docs_metodo_merge
