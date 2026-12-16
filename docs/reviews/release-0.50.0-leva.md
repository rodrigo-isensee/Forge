---
tipo: review
contrato: 1
pedido: release-0.50.0
branch: melhoria/v049-release-0500b
commit: f3bb4bd07093c49b56df4ca0d215586025facabb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: release-0.50.0, leva da 0.50.0 contra a main (E2.1)

Arquivo próprio da leva: `docs/reviews/release-0.50.0.md` é o parecer da marca (E1.5, branch `melhoria/v049-release-0500`) e fica como está.

## Escopo lido
- Commit revisado: f3bb4bd0, head do PR 1549 (a catraca só aceita `commit:` entre os commits do PR; a 1.ª publicação, na base e20d66f6, deu `diverge` no run 49701478634, E3.8). `git diff --stat e20d66f6 f3bb4bd0`: só os quatro pareceres da leva (devops, QA, review e segurança), +179; o código lido abaixo é o de e20d66f6, igual no head.
- Intervalo `origin/main..e20d66f6` (a `main` em 0.49.9; e20d66f6 é a junção do PR 1544, a marca): 23 commits de primeiro pai, os 22 merges da tabela do PR 1544 mais a junção da marca; 203 arquivos, +9554 e -284, dos quais 30 fora de `tests/`, `docs/` e `changelog.d/` (+726 e -136).
- A árvore de e20d66f6 é igual à do head do PR 1544 (c66f73ac; árvore `696b8fcb` nas duas): a junção não resolveu conflito nem mudou o patch.
- Lidos no diff contra a `main`, por inteiro: `hooks/conformidade.py`, `tests/catraca.py`, `.github/workflows/pareceres.yml`, `bin/forge-check`, `bin/forge-testes`, `bin/forge-copia`, `bin/forge-fechar`, `bin/forge_voltas.py`, `bin/forge_disco.py`, `bin/forge-init`, `scripts/jarvis`, `scripts/jarvis-forge`, `scripts/placar-mutacao.py`, `stacks/node-react/`, `docs/regras/` (R-DECISAO, R-QA, R-REVIEW, R-SEGURANCA) e as linhas mudadas de `agents/` e `skills/`. Os testes de cada item foram julgados no portão dele; aqui, o conjunto.

## Checklist
1. Escopo: os 22 PRs da leva batem com os 22 merges de `git log --first-parent origin/main..e0218fbe`, e a ordem do dono de 15/12 21:39 corta a versão no que estava na `develop`; nada de fora entra (os abertos #1540 e #1542 ficam para a 0.50.1).
2. Regras e ADRs: `tests/config.json` não muda (as invariantes ficam); nenhum `--no-verify` nem `--force` novo; o `pareceres.yml` não usa segredo nem API paga (`R-CUSTO`), só o `github.token` com `actions: write` no job. Devops (E2.3) e segurança (E2.4) cobrem o workflow e os controles; cito, sem refazer.
3. Consistência entre os itens: as guardas novas do `forge-copia` (`--enviadas`, `--instalar` por subpasta e pelo modelo) seguem o padrão do arquivo (falha fechada, sem seguir link, `O_NOFOLLOW`); o `forge-check` mantém uma fonte só para o veredito do `pr` e do `parecer delta` (`veredito_do_parecer` com `docs`). Os itens no mesmo arquivo (`bin/forge-check` em #1497, #1509, #1511, #1532, #1533 e #1536; `bin/forge-copia` em #1500, #1531 e #1535) não se sobrepõem em função, e nenhuma junção trouxe conflito.
4. Erros: as recusas novas têm rc e mensagem próprios (`repo_de_codigo` 2 e 3; `--enviadas` sai 2 sem rede ou credencial, sem apagar; `--raiz-pedidos` recusa vazio e `-`).
7. Testes: cada item trouxe os seus, e o `forge-testes` mapeia os módulos novos (`test_forge_check_pr_slug`, `test_brief_repo_fora_gerador`, `test_voltas_entrega_ligacao`, `test_forge_copia_deps`, `test_placar_duracao`); a suíte inteira da junção rodou no CI do PR 1544 (abaixo).
9. Commits: um merge por PR, cada fragmento juntado na marca; 0.50.0 nos dois manifestos, 23 entradas na seção `[0.50.0]` do `CHANGELOG.md`, `changelog.d/` só com o `README.md`.

## Regras afrouxadas da leva (tabela do corpo do PR 1544, corrigida pelo Jarvis)
Catorze PRs com o rótulo `afrouxa-regra`, relidos com `gh pr view` nos 22: #1497, #1499, #1500, #1501, #1505, #1509, #1511, #1512, #1513, #1531, #1532, #1533, #1534 e #1536, nenhum outro. A última coluna é a leitura desta E2.1, do diff de cada um contra a `main`.

| PR | Arquivo de controle tocado | Declarado no PR | Afrouxou de fato | Lido no diff (E2.1) |
|---|---|---|---|---|
| #1505 | `docs/regras/R-DECISAO.md`, `R-QA.md`, `R-REVIEW.md`, `R-SEGURANCA.md`, agentes | `R-SEGURANCA` e `R-CONFORMIDADE` no título (decisão do dono de 14/12 23:38) | **R-SEGURANCA**: o `recomendado` de privacidade sem caminho de ataque deixa de ser corrigido antes do merge e vira pergunta ao dono | confere: só a sugestão de privacidade sem ataque vira `(negocio)`; o bloqueante com gatilho não muda; `R-REVIEW` dá `bloqueante` ao negócio no diff sem decisão do dono |
| #1513 | `scripts/jarvis`, `scripts/jarvis-forge` | LIMPEZA-AO-FIM-DO-ITEM (D3 do dono, 14/12 14:25) | **LIMPEZA-AO-FIM-DO-ITEM**: o fechar dos atalhos apaga também a cópia limpa com tudo num ramo vivo do origin | confere: `varrer --apagar --enviadas` depois do `--apagar`, no resto do mesmo teto; vigente sem o modo limpa só pelo fim do item, com aviso |
| #1534 | `hooks/conformidade.py` | `R-CONFORMIDADE` (E1.2381) | **R-CONFORMIDADE**: passa só a ajuda (`--help`/`-h` sozinha) de `forge atualizar` e `forge voltar-versao` | confere: a ajuda como único argumento e o comando escrito começando pelo próprio programa; atrás de lançador, a recusa segue |
| #1536 | `bin/forge-check` | `R-CONFORMIDADE` (decisão do dono de 15/12 16:32, opção A) | **R-CONFORMIDADE**: o selo do brief de volta com `--ref` deixa de barrar a linha de sonda citada, pareada com o parecer da ref | confere: `citacoes_do_brief_de_volta` só com `Volta-de:` e `--ref`; sem `--ref`, nada muda |
| #1512 | `tests/catraca.py` | `R-CONFORMIDADE` no título; o efeito restaura uma exigência | nenhuma (aperta) | confere: o parecer que aprova exige a publicação da dona (`--publicacoes`, que o `ci.yml` já passa); sem o arquivo, falha fechada |
| #1511 | `bin/forge-check`, `bin/forge-testes` | sem afrouxamento real (catraca) | caminho novo só com `--codigo-em`; sem a opção, o brief não muda | confere: recusa caminho relativo, fora da forma, que não é topo de git ou que é o próprio repositório de controle |
| #1501 | `.github/workflows/pareceres.yml` | pedido ao dono (arquivo protegido) | nenhuma: reexecuta só o job de pareceres | confere: o veredito segue do job; passa a rodar quando chegar à `main` (o evento `status` lê a branch padrão); o custo de run é da E2.3 |
| #1509 | `bin/forge-check` | sem afrouxamento real (catraca) | nenhuma | confere: a perna sem sufixo entra na família e passa pelo mesmo `bucket == pass` |
| #1497 | `bin/forge-check`, `bin/forge_voltas.py` | não afrouxa: medida só de leitura | nenhuma (aperta) | confere: a parte de forma estranha derruba a medida (`nao-medido`), escapada em ASCII |
| #1499 | `scripts/placar-mutacao.py` | sem afrouxamento real (catraca) | nenhuma | confere: só linhas `duracao:` no stderr; stdout e rc iguais (o merge toca também o mapa do `bin/forge-testes`) |
| #1500 | `bin/forge-copia` | sem afrouxamento real (catraca) | nenhuma: modo à mão novo | confere: `--enviadas` com as travas do `--apagar`, a reconferência pela sombra e o registro no `limpeza.jsonl` antes de apagar |
| #1531 | `bin/forge-copia`, `stacks/node-react/` | sem afrouxamento real (catraca) | nenhuma (aperta) | confere: `npm ci --ignore-scripts`; o caminho do `pnpm` não muda |
| #1532 | `bin/forge-check` | sem afrouxamento real (catraca) | nenhuma | confere: só ajuda e a dica na mensagem; rc igual |
| #1533 | `bin/forge-check` | sem afrouxamento real (catraca) | nenhuma | confere: em dois repositórios nenhum teste do QA é dispensado e o aceite vem da `--raiz` dos documentos |

Os afrouxamentos reais para o título e o corpo do PR da `main` (E3.2): `R-SEGURANCA` (#1505), `R-CONFORMIDADE` (#1534 e #1536; #1505 e #1512 o declaram no título) e LIMPEZA-AO-FIM-DO-ITEM (#1513).

## Achados
- A1 (recomendado) bin/forge_disco.py:5 · `tamanho_da_copia` e `cabe_na_meta` (#1502) chegam à main sem chamador; o uso fica para o COPIA-LEVE-DISCO, já no quadro: conferir lá que a medida ganha o chamador ou sai.

## Parecer
Aprovado. A leva faz o que os 22 itens pediram, sem conflito na junção, e a tabela das regras afrouxadas bate com os rótulos e com o diff de cada item contra a `main`. O A1 é recomendado (`R-REVIEW`) e não volta ao autor.

- ci: f3bb4bd07093c49b56df4ca0d215586025facabb verde
Run 49701478634 (PR 1549, head f3bb4bd0): suíte 10/10, instalação, mutação (lista e specs do diff), bateria (passos, verificações longas, python 3.14), teto de pulados, árvore já provada na develop e catraca (conferência) em pass; `bateria (pareceres)`, `bateria` e `catraca` esperam os pareceres. A árvore de e20d66f6 (push na `develop`, run 49695101708) é a do head do PR 1544, com a suíte inteira verde no PR.
