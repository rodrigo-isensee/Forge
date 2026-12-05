---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissas
commit: 756a3057eddbdfd33e497fbb9ba6e554381a67cf
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1255, BRIEF-SELAR-CONFERE-PREMISSAS, E1.560)

Escopo: `d2dd4dd2..756a3057` (1 commit): `bin/forge-check` (+43 −6), `tests/test_selo_e_entrega.py` (classe `SelarPremissas`, 6 casos), `tests/mutantes/v049-selar-premissas.json` (SP-M1 a SP-M7), `tests/mutantes/acelera-p2-parte3.json` (V1-8 realinhado), `changelog.d/v049-selar-premissas.md`. Classe C (`forge-check pr`: protegido da catraca, `bin/forge-check`).

- ci: 756a3057eddbdfd33e497fbb9ba6e554381a67cf vermelho (run 47546810066, `suíte (python 3.12, parte 3/10)` falha em `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`; os demais checks fora `bateria` e `catraca` verdes)
- testes afetados rodados aqui: `python3 -m unittest tests.test_selo_e_entrega.SelarPremissas tests.test_citacao_p2`, 30 OK. Nenhum mutante rodado (a mutação é do CI).

## Achados
- A1 (bloqueante) tests/apoio_volta_unica.py:297 · CI vermelho: o corpus dos hooks carrega bin/forge-check como módulo e o diff soma +1106 passos (7151732 contra o teto 7150626; develop d2dd4dd2 verde no push). Grave a medida nova em MEDIDA_DO_CORPUS com o comentário e a prova em tests/provas/v0479-corpus-custo.md (+0,015%, alçada do time).
- A2 (recomendado) bin/forge-check:10304 · LINHA_QUE_CRIA dispensa a linha inteira por palavras comuns (parecer, corpo, spec, novo): quase toda linha de Entregar de review escapa da conferência de caminho. Restringir ao caminho que segue o verbo de criar, em vez da linha.
- A3 (recomendado) bin/forge-check:10327 · as dispensas `/.forge-contrib/wt/` e `/tmp/` não têm teste do ramo; SP-M6 só cobre `declarado`. Um caso com cada caminho no Entregar fecha o falso positivo.
- A4 (recomendado) docs/pedidos/v049.md:270 · o corte H1 (desenho existente e pergunta aberta) diz "ficam para ideia", mas não há ideia registrada no quadro; traga as duas como ideias depois do merge.

## Sondas
- S1 · gh run view 47546810066 --job 145757289168 --log-failed · espera: test_corpus_nos_dois_hooks verde · obtido: 7151732 interpretador, acima do teto de 7150626 (medida 7150626 mais o ruído 0)

## Parecer
Reprovado por A1, só ele. O desenho bate com o cartão no corte declarado (PR da prova contra o PR da `Branch:` e caminho do `Entregar` com a regra do `Ler`); desenho existente e pergunta aberta ficaram fora com motivo e sonda no corpo do PR. Um comportamento só (premissa conferível do selo), cerca de 40 linhas de código, abaixo do teto H1. A extração `caminhos_que_faltam` preserva o veredito do `Ler` (`tests.test_citacao_p2` verde; V1-8 realinhado). O `gh` sem rede só avisa (`pr_da_branch` devolve `None`), e a branch sem PR (`{}`) reprova com motivo próprio.

Testes: 4 dos 6 casos caem sem o conserto (corpo do PR); o falso de `gh` responde só a `pr view melhoria/x --json number,state,headRefOid`, o nome exato que o script pede (checklist 12). Mutantes: uma por linha de guarda (SP-M1 a SP-M7), cada um com o teste que o mata; SP-M7 depende de `bin/so-na-branch` existir só na ref da branch, o que o caso garante (commit depois do `Base-sha`, arquivo apagado do disco). Fragmento de changelog presente; corpo do PR com os ataques A1 a A8.

A1: o teto do corpus está na medida exata (ruído 0), e o `bin/forge-check` cresceu; os PRs anteriores que tocaram o módulo (PENDENCIAS-DO-TEXTO, GRUPO-B-MOVIMENTO-PROXIMO) gravaram a medida nova com comentário e prova. Sugestão: medir no CI (parte 3/10), gravar `interpretador` = medida − 460 e o bloco de comentário no padrão; subprocessos seguem 6816. Severidade: bloqueia (defeito provado: suíte vermelha).
