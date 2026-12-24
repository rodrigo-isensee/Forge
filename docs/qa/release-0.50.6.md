---
tipo: qa
contrato: 1
pedido: release-0.50.6
branch: melhoria/release-0.50.6
commit: 888ca01e1a2a4c4a60f099b2f1baaba6c12cb66a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-23
---
# QA: release-0.50.6 (leva da 0.50.6 contra a main, v049 E1.3602)

Aprovado. Julgado o conjunto `origin/main` (7fd066e49) até a marca 52ec878db, PR 1697. Não há defeito crítico nem alto, e não achei regressão. A marca muda só a versão nos dois manifestos, o `CHANGELOG.md` e os 20 fragmentos apagados em relação a ae2c6acb8, o commit da leitura antecipada (`docs/kanban/leva-0506-qa.md`, fora desta branch).

- ci: 888ca01e1a2a4c4a60f099b2f1baaba6c12cb66a verde

Lido com `gh pr checks 1698`, no head 888ca01e1: suíte em 10 partes, teto de pulados, baterias, instalação, mutação e catraca em success; os pulados são os de push na develop. Só `bateria (pareceres)` e `bateria` falham.

afrouxamento real: não

## Revalidação (v049 E1.3615)
- Delta conferido no git, `52ec878db..9da4d7009`: só mudam os quatro pareceres `release-0.50.6.md` (`docs/reviews/`, `docs/qa/`, `docs/security/`, `docs/devops/`). Nenhum código, versão nem changelog.
- A develop em 8eb3ce531 tem a mesma árvore de eac9697b8, e a main segue em 7fd066e49.
- O `pedido:` passa de v049 para release-0.50.6, o que a promoção procura. O veredito, os achados e as tabelas não mudam; não repeti os cenários.
- E1.3624: o código julgado é o de 52ec878db203e8b66166cac40716a46fd0a686af (Revisar-sha, PR 1697). Entre ele e o head 045309be5 do PR 1698, `git diff --name-status` lista só os quatro pareceres acima. O `commit:` passa para esse head porque a conferência de publicação exige um commit do PR.
- E1.3632: o `commit:` passa para 888ca01e1. Conferido no git, `52ec878db..888ca01e1`: mudaram só os quatro pareceres `release-0.50.6.md` e o `CHANGELOG.md`. O commit 888ca01e1 troca duas entradas da seção 0.50.6 e nada mais.
- A1 fechou: a nota nomeia `.forge/run/versao-nova`, `.forge/run/abertura` e `sandbox.filesystem.denyWrite`. Verdadeiro no código: são as duas entradas da migração 0.50.5, que só age com o sandbox ligado; de 0.50.5 para 0.50.6 ela não entra (`bin/forge-upgrade` só aplica versões acima da atual). Ensaio em 888ca01e1 (projeto 0.50.5, sandbox ligado, sem as entradas): grava 0.50.6, o settings não muda e nem o upgrade nem o doutor citam a falta.
- A2 fechou: `bin/forge-copia:673` tem `ESPERA_AUTOMATICA = False`, o `--instalar` só cria a espera com ela ligada, e a main (0.50.5) tem o mesmo valor.
- O veredito não muda; fora o ensaio acima, não repeti os cenários.

Dos achados, A3 é o bug médio e A4 o baixo do frontmatter: seguem para cartão (`R-QA`).

## Achados
- A3 (recomendado) bin/forge-upgrade:201 · a parada da migração 0.50.5 manda voltar à origem e apagar a branch, e a última linha manda resolver na branch nova; repetir sem apagar diz "já foi mesclada". Reproduzido. Já é o A1 do parecer do upgrade-para-sem-migrar.
- A4 (recomendado) bin/forge-upgrade:135 · saída de migração fora da codificação do stdout (latin-1 forçado) derruba o upgrade sem gravar a versão. Visto no parecer do upgrade-mostra-saida, não repetido aqui; nenhuma migração atual imprime caractere assim.

## Critério → teste → resultado
| Critério (E1.3602) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Projeto novo nasce na 0.50.6 | CT-1 | n/a | passou |
| Atualização de 0.50.5 para a marca | CT-2 | repetir a atualização | passou |
| Settings fora do formato já na 0.50.5 (D1) | CT-3 | versão já gravada | confirmado; avisado no corpo e no changelog, com as duas entradas |
| Settings fora do formato vindo de 0.50.4 (D2) | CT-4 | parada, correção e repetição | passou, com o A3 |
| Corpo do PR avisa do `denyWrite` | leitura do corpo, seção "Para quem atualiza" | n/a | passou |
| Seção 0.50.6 diz só o que foi entregue | CT-5 | 20 entradas contra 20 PRs | passou; as duas omissões (A1, A2) fecharam em 888ca01e1 |
| Regras afrouxadas | CT-6 | `origin/main` contra a marca | nenhum afrouxamento real |

## Cenários e resultado real
Cenários em cópias por `git archive` de `origin/main` e de 52ec878db, numa pasta de rascunho, com HOME próprio e projeto com branch `develop`.

| CT | Passos | Obtido |
|---|---|---|
| CT-1 | `forge-init --stack python` e `forge-upgrade` da marca; `forge-status --raiz` | rc 0, versão 0.50.6; "nada a fazer"; status rc 0 |
| CT-2 | `forge-init` da main; `forge-upgrade` da marca; repetir | rc 0, branch `forge/upgrade-0.50.6`, só `.forge/versao` muda; repetir: "nada a fazer" |
| CT-3 | settings com chave repetida, versão 0.50.5; `forge-upgrade` | rc 0, grava 0.50.6, nada diz; nenhuma das duas entradas no settings |
| CT-4 | o mesmo com versão 0.50.4; corrigir na `develop`; repetir sem e com `--apagar-mesclada` | rc 1, versão fica 0.50.4; rc 2 ("já foi mesclada"); rc 0, grava 0.50.6 e as entradas entram |
| CT-5 | fragmentos por PR no `git log`, cada entrada contra o diff; extração das notas como no `release.yml` | 20 PRs novos com um fragmento cada; #1672 e #1676 sem; 20 entradas, sem `Guarda: não` |
| CT-6 | `python3 -I tests/catraca.py --modo regras --base origin/main --head HEAD` | rc 1: três recusas e sete "confira no parecer", os mesmos da tabela do corpo |

Projeto novo segue sem as duas entradas no `denyWrite` do modelo (CT-1); o corpo declara a pendência.

As bordas por comando da leitura antecipada (`forge-status`, `forge-check`, `forge-fechar`, `forge-copia deps --selar`, `forge-mutante`, `forge-testes --regerar`, o passo `testes` do `release.yml`) valem para este head, porque o código é o mesmo de ae2c6acb8. Não as repeti.

## Regras afrouxadas na versão
| Regra ou controle | PR | O que muda | Afrouxa? |
|---|---|---|---|
| `.github/workflows/release.yml` | #1684 | suíte em 10 partes com teto de pulados; `testes` só passa com a prova da árvore ou tudo em success; só o `release` escreve | não |
| `bin/forge-check` | #1675 | etapas arquivadas viram partes; falha ao gravar não tira nada do pedido; nenhum portão muda | não |
| teste da causa de CPU (`tests/test_forge_mutante_teto.py`) | #1692 | muda o texto da causa; medida e teto iguais; a asserção proíbe mais | não |
| testes da migração 0.50.5 | #1683 | de saída 0 com aviso para saída 1 | não; aperta |
| testes do `release.yml` (`test_ci_local`, `test_forge`, `test_suite_partes`) | #1684 | asserções do job único trocadas pelas das partes | não |

Não há `skip` nem `expectedFailure` novo em `tests/`. O PR para a main precisa do rótulo do dono por causa das três recusas do CT-6, como o corpo diz.

## Acessibilidade
Não se aplica: a leva não tem tela.

## Não verificado
- Suíte e mutação locais: só as do CI.
- `release.yml` novo no GitHub: a primeira execução é a da própria 0.50.6.
- `forge atualizar`, volta de versão, abertura automática, sessão com hooks, promoção real de dependências e fechamento real com `gh`.
- Do corpo, sem ensaio meu: a falta de volta para a 0.50.5 e a âncora antiga que deixa de ser lida. As duas estão só no corpo do PR, não nas notas da release.
