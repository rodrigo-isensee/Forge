---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-renomeia-laco
commit: b83e141e995010dd862c50dde2b17d702667fb04
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (semáforo PR-3, o laço do hook se chama esperar_na_fila, PR 1655)

Etapa E1.3323, sobre a entrega da E1.3313. O diff foi lido contra a base fcc789a27, em um commit. Código de produção: `hooks/pesado.py` (+2/-2). Fica bem abaixo do teto H1.

## Achados
- A1 (recomendado) tests/test_esperar_a_vez_unica.py:92 · A medida do cartão é uma só `def esperar_a_vez` em `bin/` e `hooks/`, mas o teste só lê três arquivos de `bin/`. Nome antigo de volta em `hooks/pesado.py`, por alias, passa verde (sonda executada). Cartão: SEMAFORO-ALIAS-SEM-TESTE.

## Parecer
Aprovado. O PR faz o que o corte PR-3 do desenho pede, nem mais nem menos.

Equivalência provada por comparação, não só por leitura: o `hooks/pesado.py` da base, com `esperar_a_vez` trocado por `esperar_na_fila`, é idêntico byte a byte ao do head (`cmp`). O nome novo não existia na base, então não há colisão. Mensagens, códigos de saída e tempos são os mesmos.

Chamadores:
- Busca no repositório inteiro: em `hooks/`, o nome antigo sumiu. A única definição que resta em `bin/` e `hooks/` é a de `bin/forge_semaforo.py:27`, a do cliente.
- Quem importa o hook usa outros nomes: `bin/forge-status`, `hooks/_maquina.py` e `hooks/agentes.py` (listados no PR), e também `bin/forge-pesado` e `bin/forge-mutante`, que o PR não lista e que conferi aqui. Nenhum quebra.
- `hooks/hooks.json` e o cliente chamam o hook pelo caminho do arquivo, não pelo nome da função.
- Os pareceres e provas antigos que citam o nome antigo são registro histórico e ficam como estão.

Testes: quatro linhas mudam em dois arquivos, só o nome chamado, sem asserção alterada, como a etapa manda.

Mutantes: nenhuma linha de guarda mudou. Os dois da spec `tests/mutantes/v049-semaforo-renomeia-laco.json` (a chamada em `hooks/pesado.py:497` e a guarda da sessão que acabou, `:530`) morreram no job de mutação do CI deste head. Localmente não rodaram: o semáforo recusou nas três tentativas, com a carga da máquina acima do teto.

Rodei localmente `test_hooks_pesado`, `test_pesado_v046`, `test_pesado_fila` e `test_esperar_a_vez_unica`: 46 testes, OK, 1 pulado.

Lacuna declarada no PR (nenhum teste acusa um alias do nome antigo em `hooks/`): não bloqueia.
- Confirmei a lacuna: com `esperar_a_vez = esperar_na_fila` acrescentado ao hook, os quatro módulos acima mais o `test_forge_semaforo` seguem verdes (55 testes).
- O alias não mudaria comportamento. O dano seria só de leitura, a volta dos dois papéis com um nome, e o head não o tem.
- A lacuna é anterior ao PR, e a etapa veda teste novo. Não há defeito provado nem requisito descumprido (`R-REVIEW`).
- Sugestão para o cartão: no `test_uma_so_definicao_da_espera_nos_bin`, percorrer também `hooks/*.py`, procurar a definição e a atribuição do nome, e afirmar um mínimo de arquivos lidos. Um alias com outro nome não merece teste.

Commit: um só, coerente, em Conventional Commits em português. O fragmento de changelog está presente e correto, e o PR traz o critério de reversão. Segurança é do parecer do `security-engineer` (`R-SEGURANCA`), e aqui não a refaço.

- ci: b83e141e995010dd862c50dde2b17d702667fb04 verde
gh pr checks 1655 no head (run 51049529064, concluído com sucesso): suíte 1 a 10 de 10, instalação, verificações longas e mutação da spec do diff em pass; só `bateria (espera parecer)` pendente, que espera os pareceres.
