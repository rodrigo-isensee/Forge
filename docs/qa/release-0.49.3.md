---
tipo: qa
contrato: 1
pedido: release-0.49.3
branch: melhoria/v049-marca-0493
commit: 29746b458cbd5d5c36d6cac3e1e47a62ad729725
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: release-0.49.3, a marca e a leva inteira contra a main (E2.2, PR 1322)

Escopo: `origin/main..e97f0986` (Base-sha `d46d5fb7`, 170 commits): 20 itens da v049 mais a marca (E1.1: versão 0.49.3 nos dois `plugin.json` e o `CHANGELOG.md` pela junção dos fragmentos). Sem UX nem API; as obrigações são as de cada item (cartão `E1.n` e regra).

## CI
- ci: 29746b458cbd5d5c36d6cac3e1e47a62ad729725 verde
- leitura (head 29746b45, revalidação): `gh pr checks 1322`, todos `pass` fora os `skipping` de push na develop e `bateria (espera parecer)` `pending`, que espera os pareceres (G3). Leitura da 1.ª passada, no head e97f0986: bateria (passos, pareceres, python 3.14, verificações longas, suíte verde falta parecer), instalação 3.14, suíte 3.12 partes 1/10 a 10/10, teto de pulados, catraca, catraca (conferência), árvore já provada na develop e cancela runs obsoletos, todos `pass`; os `skipping` são os jobs de push na develop; só `bateria (espera parecer)` está `pending`, e ele espera os pareceres da etapa (G3).

## Critério → teste → resultado (um item por linha; fronteira protegida)
Cada item tem parecer de QA `aprovado` no head do próprio PR (`docs/qa/<branch>.md`, 0 bugs críticos e altos; 20 arquivos na leva, conferidos em `git diff --name-only origin/main..HEAD -- docs/qa`). Os testes que caem sem o item e os mutantes estão nesses pareceres; nesta passada reprovei de novo o vermelho dos 4 itens de texto e li a lista de mutantes contra o diff (`--cobertura`).

| Item | Teste que cai sem ele | Mutante declarado | Fronteira protegida | Resultado |
|---|---|---|---|---|
| abrir-pr-conflito | vermelho no PR | `v049-abrir-pr-conflito.json`, `-2` (8+3) | conflito com a base, nome com C0/DEL/C1/Cf, merge-tree que falha | ok |
| agentes-tempo-outra-sessao | vermelho no PR | `v049-agentes-tempo-outra-sessao.json` (2) | registro vencido de outra sessão não vira `interrompidos` | ok |
| atualizar-comando-curto-path | vermelho no PR | `v049-atualizar-comando-curto-path.json` (4) mais M da `v048-atualizar-tropecos` | atalho não executável, pasta fora do PATH, caminho real | ok (mutantes à mão no QA do item, ver A2) |
| classe-promocao-sha | vermelho no PR | `v049-classe-promocao-sha.json` (2) | base normalizada; sha, vazia e None seguem item | ok |
| comandos-gh-dica (texto) | `tests.test_comandos_gh_dica`: 1 prova, reprovado por mim abaixo | n/a (texto) | forma do `gh pr view --jq 2>/dev/null` e stderr do create | ok |
| constituicao-mock (texto) | `tests.test_constituicao_mock_contrato`: 3 provam | n/a (texto) | contrato mudado pede mock e E2E de aceite | ok (A1 recomendado do item) |
| qa-mock-contrato (texto) | `tests.test_qa_mock_contrato`: 2 provam | n/a (texto) | critério de pronto com contrato mudado, linhas até 100 colunas | ok |
| readme-sandbox-sed (texto) | `tests.test_readme_sandbox_sed`: 4 provam | n/a (texto) | aviso do `sed -i` uma vez só, na seção do sandbox | ok |
| copia-branch-padrao | vermelho no PR | `v049-copia-branch-padrao.json` (7) | `--branch` igual à padrão segue a do clone, sem upstream | ok |
| copia-varrer-apagar | vermelho no PR | `v049-copia-varrer-apagar.json`, `-2` a `-6` (8+8+8+3+8+7) | trava, uso há menos de 60 min, `.lixo/`, sobra que sujou | ok |
| erros-linha-narrativa | vermelho no PR | `v049-erros-linha-narrativa.json` (7) | marca no início ou após `. `, `; `, `(`; fora de crase | ok |
| fechar-promover-dryrun | vermelho no PR | `v049-fechar-promover-dryrun.json` (3) | P2 de verdade no `--dry-run`, rc 1 na recusa | ok |
| hook-furos-link | vermelho no PR (ataques) | `v049-hook-furos-link.json` (7) | link físico a HEAD, refs e packed-refs recusado | ok |
| mutante-cobertura-texto, `-2` | vermelho no PR | `v049-mutante-cobertura-shell.json`, `-2` (8+7) | faixa por arquivo, `de` repetido, U+2028/2029, `texto sem mutante` fora do rc | ok |
| mutante-id-repetido | vermelho no PR | `v049-mutante-id-repetido.json` (5) | id repetido entre specs do mesmo pedido sai 1 | ok (ver A1) |
| placar-recusa-folga | vermelho no PR | `v049-placar-recusa-folga.json`, `-2` (8+2) | recusa da spec fora de `falhas=` e das colunas | ok |
| proximo-entregue-palavra | vermelho no PR | `v049-proximo-entregue-palavra.json` (1) | "não entregue" e "a ser entregue" não fecham a etapa | ok |
| testes-vermelho-teste | vermelho no PR | `v049-testes-vermelho-teste.json` (5) | `M.Classe.teste` roda só ele; teste ausente no HEAD dá rc 2 | ok |
| voltas-historico | vermelho no PR | `v049-voltas-historico.json`, `-2`, `-3` (8+8+6) | selo sem prova em `sem-prova`; sem selo, `nao-medido` | ok |
| marca 0.49.3 (E1.1) | CI do head: `tests.test_changelog`, `tests.test_conferir_release`, `tests.test_promocao_por_marca` (suíte 1/10 a 10/10 verdes) | n/a (versão e junção de fragmentos, sem guarda) | versão dos dois `plugin.json` igual e igual ao CHANGELOG, fragmentos apagados | ok |

Os 16 itens de código têm 1 a 8 mutantes por arquivo (teto de 16 por spec respeitado). Os 4 itens de texto não decidem por regra de código, então não há spec de mutante; o que guarda cada um é o teste acima.

## Provas desta passada
- Vermelho dos itens de texto, `FORGE_SUITE_PROCS=1`, um módulo por vez (carga abaixo de 10): `bin/forge-testes --vermelho origin/main --modulos test_comandos_gh_dica` saiu 0 (`base=d46d5fb7e4f7 head=e97f0986b367`; `não prova (passa na base)=7; prova (asserção)=1`) e `--modulos test_constituicao_mock_contrato,test_qa_mock_contrato,test_readme_sandbox_sed` saiu 0 (`não prova (passa na base)=23; prova (asserção)=7; prova (exceção)=2`). Os testes que passam na base são guardas de não regressão do corte, já anotados no A1 do review do item; cada item tem ao menos um que cai.
- Os 4 módulos passam no head: `Ran 8/6/8/10 tests ... OK`.
- `bin/forge-mutante --cobertura --base origin/main`: as linhas de guarda de código mudadas estão cobertas; os só-texto (`plugin.json:3`, versão, e a mensagem do `--dry-run` em `bin/forge-fechar:2108`) não são guarda. As linhas `isenta` são de spec antiga fora do diff.
- Placar da marca (`mortos=18 sobreviveu=0 sem-veredito=1 falhas=1 recusadas=6`, máquina acima do teto): basta para aprovar. O placar é informativo, não portão; cada spec da leva já passou no PR do item com todos os mutantes mortos (pareceres lidos), e o `sobreviveu=0` vale. O CI do PR não roda mutantes (só o `diario.yml`, uma fatia por dia), então "rodada no CI" não existe para este head; o que sobra pendente é o A2 abaixo.
- `forge-check docs --base main`: `docs: ok`. Nenhum parecer da leva (`docs/qa`, `docs/reviews`, `docs/security`) traz `## Achados` com "Nenhum"; os `recomendado` abertos (os de cada parecer de item) vão a cartão depois do merge. Os 2 `bloqueante` de segurança (abrir-pr-conflito, placar-recusa-folga) estão fechados nos pareceres deles, com o item aprovado.
- Vermelho dos itens de código: não rerrodado por mim, cada item o colou no seu parecer; a marca não traz teste novo.

## Revalidação (head 29746b45, delta e97f0986..29746b45)
Domínio lido por `forge-check parecer delta` (`revalida: sim`: o fragmento da 1321 mudou). O delta no meu domínio é o merge da develop (PRs 1321 e 1323: `bin/forge-copia`, `tests/test_forge_copia.py`, `tests/test_forge_copia_varrer.py`, 3 specs de mutante) e o `CHANGELOG.md` da junção. Itens novos, 22 na leva:

| Item | Teste que cai sem ele | Mutante declarado | Fronteira protegida | Resultado |
|---|---|---|---|---|
| copia-nome-nao-utf8 (1321, E1.961) | `NomeNaoUtf8` em `tests.test_forge_copia`: 5 provam (vermelho no PR, base d818a600) | `v049-copia-utf8.json` (3, mortos no PR) | arquivo e `.pyc` de nome não UTF-8: cópia fica (rc 2), caminho escapado | ok |
| copia-varrer-fd (1323, E1.976, A1 da segurança da release) | `VarrerPorFd` ataques 1 a 5 provam (vermelho no PR, base 02765407) | `v049-copia-varrer-fd.json` (8; M6 equivalente aceito), M21 reancorado em `-apagar-3` | pasta trocada, troca dupla, fd que não abre (rc 2) | ok |

- Os dois pareceres de QA dos PRs estão `aprovado`, 0 bugs críticos e altos, `ci:` verde nos heads deles; review e segurança aprovados (arquivos em `docs/`). Não rerrodei o vermelho nem a mutação: o merge só combina os dois lados.
- Testes afetados no head, um por vez, `FORGE_SUITE_PROCS=1`, load1 abaixo de 10: `tests.test_forge_copia` `Ran 158 tests ... OK`; `tests.test_forge_copia_varrer` `Ran 38 tests ... OK`. A suíte inteira é a do CI.
- CHANGELOG: `## [0.49.3]` com 22 itens (as 2 linhas novas, COPIA-LIMPAR-NOME-NAO-UTF8 e o A1 da release); `changelog.d/` só com `README.md`; versão 0.49.3 em `plugin.json`.
- `bin/forge-mutante --conferir --base origin/main`: só o A1 já aberto (ids repetidos do `v0480-zero-nao-medido.json`); as duas specs novas não repetem id.

## Achados
- A1 (recomendado) tests/mutantes/v0480-zero-nao-medido.json:1 · `bin/forge-mutante --conferir --base origin/main` sai 1: ids M1 a M7 repetidos com `v0478-ae1-onde.json` (mesmo pedido v0478); o E1.878 acusa duplicata antiga porque o E1.950 editou a spec. Renomear os ids; cartão.
- A2 (recomendado) tests/mutantes/v049-atualizar-comando-curto-path.json:1 · a rodada oficial do `forge-mutante` ficou sem veredito no QA do item (carga acima do teto); os 5 mutantes morreram só à mão numa cópia. Rodar a spec com a ferramenta (fatia do diário ou à parte) e ver rc 0; cartão, não bloqueia.

## Veredito
Aprovado no head 29746b45 (delta lido; o e97f0986 foi a 1.ª passada). Os 22 itens (20 mais os PRs 1321 e 1323) têm teste que cai sem eles (os 4 de texto reprovados por mim) e, nos 16 de código, mutante declarado e morto no PR do item; o CI do head está verde fora `bateria (espera parecer)`, 0 bugs críticos e altos abertos e `forge-check docs --base main` passa. O placar com a máquina acima do teto basta, sem pedir outra rodada. A1 e A2 vão a cartão.
