---
tipo: review
contrato: 1
pedido: release-0.50.3
branch: melhoria/marca-0.50.3
commit: 1fb0dbb527740ccac1ffe22fe1202374664fbed6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: release-0.50.3, leva da 0.50.3 contra a main (E2.1, revalidação E2.6)

## Escopo lido
- Commit revisado: 1fb0dbb5 (volta 1; a 1.ª rodada leu fdcf3b71), head do PR 1605 (marca da 0.50.3, base `develop`, Base-sha 02bf98c0). Revisor que não é o autor da marca, numa cópia própria (`forge-copia clone --revisao`).
- Leva: `git log --first-parent origin/main..fdcf3b71` dá 26 commits, os 24 merges #1573 e #1578 a #1600 mais a marca (1128fc98) e os pesos regerados (fdcf3b71). `git diff origin/main 86a14f29` sai vazio: a `main` (361661ce) tem a árvore da marca da 0.50.2, então o conteúdo da leva é exatamente o desses 24 PRs e dos 2 commits da marca.
- Código de controle tocado na leva (`git diff --stat origin/main fdcf3b71`): `bin/forge-check`, `bin/forge-fechar`, `bin/forge-copia`, `bin/forge_pareceres.py`, `hooks/conformidade.py`, `hooks/medir-maquina.py`, `tests/catraca.py`, `.github/workflows/ci.yml` e `diario.yml`, `scripts/arvore-testada.py`, além de `bin/forge-atualizar`, `bin/forge-init`, `bin/forge_sempre_atual.py`, `scripts/jarvis-forge` e `scripts/pesos-do-ci.py`. Nenhuma mudança em `docs/regras/`, `tests/config.json` nem `.githooks/`.

## Checklist
1. Marca: os 24 fragmentos de `changelog.d/` na Base-sha batem 1 a 1 com as 24 branches mescladas (`diff` dos nomes vazio). As 27 linhas `- ` dos fragmentos estão todas entre as acrescentadas ao `CHANGELOG.md` (27 de 27, nenhuma faltando), na seção `## [0.50.3] - 2026-12-19` abaixo de `[Não publicado]`, sem nenhuma linha antiga removida. `changelog.d/` fica só com o `README.md`. Versão 0.50.2 para 0.50.3 em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`, patch, maior que a da `homolog` (0.50.2).
2. Rótulos lidos por `gh pr view` nos 24 PRs: `afrouxa-regra` em #1578, #1579, #1581, #1582, #1583, #1589, #1591, #1593 e #1597, a mesma lista do corpo do PR 1605.
3. #1581 mesclado no head a9a9869a, depois do merge da develop (6e35ef40) e com os três pareceres revalidados com `commit: 6e35ef40` (E1.2964 a E1.2966): o conflito resolvido passou de novo pelos portões.
4. `--disparo` (#1584, #1585, #1586, #1599): nenhum chamador na leva (grep fora de testes e pareceres só acha o próprio `bin/forge-fechar`); a opção só acrescenta recusas ao caminho manual (passo 3c, releitura no passo 6, aprovado puro, herança estreita), e o `--armar` segue recusado. A D2 do dono (16/12 09:07) pede o rótulo no PR que ligar o disparo; esse PR ainda não existe.
7. Pesos: o fdcf3b71 regera `tests/pesos-d4.json` e leva `test_conferencia_dois_pedidos` de 219.9 s para 255.7 s, acima do limite de 225 s (25% do teto de 900 s do job). O `test_pesos_teto` falha no CI (parte 5/10, abaixo) e nesta cópia (`python3 -m unittest tests.test_pesos_teto`: FAILED, failures=1, a mesma mensagem). É a mesma classe do A1 da 1.ª rodada da 0.50.2 (`test_forge_mutante`), resolvida lá pela divisão em chaves `módulo.Classe`. Resolvido na volta 1 (abaixo).
9. Commits da marca no padrão (`chore(release)`, `chore(ci)`), com a etapa.

## Regras afrouxadas da leva
Lido no diff de cada merge (`git diff <merge>^1 <merge>`), não só no rótulo.

| PR | Controle tocado | Rótulo | afrouxamento real | Motivo (lido no diff) |
|---|---|---|---|---|
| #1573 | `bin/forge-fechar` (passo 6) | não | não | o exigido só conta de rodada `pull_request` deste PR e desta base; só estreita |
| #1578 | `bin/forge-check` (`veredito_trocado`, `parecer_publicado_na_volta`) | sim | sim | com o parecer trazido, as versões do próprio arquivo antes do `parecer conferido` P deixam de contar na troca de veredito; os outros arquivos da pasta seguem desde o Base-sha |
| #1579 | `hooks/conformidade.py` | sim | não | aperta: recusa na hora a linha `DECISÃO DO DONO` nova à mão, com trava também na sessão do Forge; a linha protegida passa a ser a união com o predicado do leitor |
| #1580 | só skill e teste | não | não | texto do `esperar-estado` |
| #1581 | `bin/forge-check` (selo, `completar_fora`, trava do pedido) | sim | sim | corte M16 do R-BRIEF: a etapa de outro papel acrescentada depois do `gerar` vira linha `corrigido: Fora do escopo` em vez de reprovar; coberto pela DECISÃO DO DONO de 16/12 10:17 (Q1, opção D), com R1 a R6 |
| #1582 | `bin/forge_pareceres.py`, `tests/catraca.py` | sim | não | aperta: o comentário apontado por mais de um status do contexto não vale nos dois leitores |
| #1583 | `.github/workflows/ci.yml`, `scripts/arvore-testada.py` | sim | não | aperta: o selo `suíte inteira, árvore testada` é exigido sempre no `--do-pr`; a guarda `if selo:` sai porque o ramo passa a valer sempre |
| #1584 a #1586, #1599 | `bin/forge-fechar` (`--disparo`) | não | não | opção sem chamador; só acrescenta recusas ao fechamento manual |
| #1587 | `bin/forge_sempre_atual.py` | não | não | a abertura confere o sha instalado; nenhuma regra |
| #1588 | `bin/forge-atualizar`, `bin/forge-init` | não | não | marketplace; nenhuma regra |
| #1589 | `bin/forge-check` (`conferidos_do_historico`) | sim | sim | a linha `parecer conferido` com sha de blob, antes ilegível para sempre (falha fechada), passa a valer pela linha de correção posterior, presa ao blob que o commit C grava |
| #1590 | `scripts/jarvis-forge` | não | não | o `GH_TOKEN` herdado é descartado; só o `claude` recebe o do login do `gh` |
| #1591 | `bin/forge-copia` (`varrer --apagar`) | sim | sim | sai o `git worktree remove` sem `--force`, que recusava a worktree suja que a conferência deixasse passar (o teste dele saiu); fica a conferência de novo no `.lixo/` |
| #1592 | `scripts/pesos-do-ci.py` | não | não | mensagem do `--conferir` |
| #1593 | `.github/workflows/diario.yml` | sim | não | 4 partes por peso no lugar de 3 por índice; cada spec da fatia cai numa parte só, tetos de 60 min e 900 s iguais |
| #1594 | `bin/forge-fechar` (avisos do passo 1) | não | não | só o stderr do recomeço; violações e código iguais |
| #1595, #1598 | specs de mutantes | não | não | specs realinhadas |
| #1596 | `hooks/medir-maquina.py` | não | não | apaga o `.tmp` quando a troca falha |
| #1597 | `bin/forge_pareceres.py` (`lista_fechada`) | sim | não | aperta: `--no-replace-objects` e recusa da lista que não é arquivo comum |
| #1600 | `bin/forge-copia` (`limpar`) | não | sim | como no #1591, sai o `git worktree remove` sem `--force` do `limpar`; ao contrário do `varrer`, não há nova conferência da sujeira depois da troca de nome (só o inode); ver A2 |
| #1605 (marca) | `tests/pesos-d4.json` | não | não | pesos regerados e divididos por classe na volta 1 |

Afrouxamento real em #1578, #1581, #1589 e #1591 (rotulados) e no #1600 (sem rótulo, mínimo); #1579 e #1583 apertam, apesar do rótulo.

## Volta 1 (E2.6, head 1fb0dbb5)
Delta lido: `git diff fdcf3b71 1fb0dbb5` fora de `docs/qa/` (o parecer do QA) toca só `tests/pesos-d4.json` e `docs/engineering/achados-recorrentes.md`.
- A1 da 1.ª rodada resolvido: `test_conferencia_dois_pedidos` passa a 97.4 s mais as chaves `.ReprovadoEscondido` (104.8 s) e `.AnexoDoBriefDoPortao` (53.5 s); soma 255.7 s, igual à anterior, todas abaixo de 225 s. As duas classes existem no módulo (tests/test_conferencia_dois_pedidos.py:498 e :1008), no padrão `módulo.Classe` da volta da 0.50.2 (`test_forge_mutante.Cobertura`). `python3 -m unittest tests.test_pesos_teto` nesta cópia: OK (2 testes); no CI, parte 5/10 em pass.
- AR-16 gravado (docs/engineering/achados-recorrentes.md:30), no formato do arquivo, vezes 2, última tests/pesos-d4.json:86, como pedido na 1.ª rodada.
- Tabela das regras afrouxadas no corpo do PR 1605 corrigida: afrouxamento real em #1578, #1581, #1589, #1591 e #1600 (sem rótulo, pedido ao dono); #1579 e #1583 listados como apertos. Bate com a tabela acima.
- A2 e A3 seguem recomendados, fora do delta, para cartão.

## Achados
- A2 (recomendado) bin/forge-copia:721 · o limpar da worktree perdeu a recusa do git worktree remove para a cópia suja e, ao contrário do varrer (bin/forge-copia:1076), não confere a sujeira de novo depois da troca de nome: a escrita na janela se perde. Confira a sujeira no .lixo antes do rmtree.
- A3 (recomendado) README.md:38 · manda `export GH_TOKEN` antes do jarvis-forge, que agora descarta o GH_TOKEN herdado e avisa (README.md:37); o mesmo em skills/falar-com-o-dono/nao-trava.md:16. Tire o export do caminho do Forge.

## CI
- ci: 1fb0dbb527740ccac1ffe22fe1202374664fbed6 verde
  `gh pr checks 1605`, run 50537077949 (pull_request, headSha 1fb0dbb5, conclusion success): as 10 partes da suíte, instalação, mutação (lista e specs do diff), catraca e catraca (conferência), árvore já provada e as baterias em pass; `bateria (espera parecer)` aguarda os pareceres. Na 1.ª rodada (fdcf3b71, run 50532026182) a parte 5/10 falhava pelo A1.

## Parecer
Aprovado no head 1fb0dbb5. Na 1.ª rodada (fdcf3b71, não publicada) o parecer era reprovado pelo A1 (pesos regerados acima do teto de 225 s); a volta dividiu a unidade, o CI ficou verde e o AR-16 foi gravado. O resto da marca está correto: fragmentos, seção e versões conferidos, e os 24 PRs da leva passaram pelos próprios portões. A tabela acima é a das regras afrouxadas para o PR `homolog` → `main`, e o corpo do PR 1605 já a reflete. A2 e A3 são recomendados e viram cartão.

afrouxamento real: sim (#1578, #1581, #1589, #1591 e #1600, este sem rótulo)
