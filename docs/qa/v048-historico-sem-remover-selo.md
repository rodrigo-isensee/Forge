---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-historico-sem-remover-selo
commit: 91ca41499d8a880e966e0156e39a4197e677e8ea
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 historico-sem-remover-selo (E14.1276, PR 1128)

- ci: 91ca41499d8a880e966e0156e39a4197e677e8ea verde

`gh pr checks 1128` no head: suíte 1/10 a 10/10, python 3.14, passos, pareceres, verificações longas, teto de pulados, instalação e conferência da catraca passam. Só `catraca` (que espera o parecer) está em falha, fora da leitura (PARECER-LE-O-CI).

## Achados
- A1 (recomendado) tests/test_historico_sem_remover_selo.py:104 · nenhum controle roda `forge-check anotar` nem o arquivamento de etapas do fechamento pelo hook; sondei à mão e passam (exit 0), mas sem teste uma mudança futura no `historico_pelo_bash` pode barrá-los sem queda.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Write/Edit/MultiEdit que tira ou muda linha protegida recusa (8 casos) | test_cada_caminho_de_escrita_que_tira_a_linha_recusa | conteúdo não texto, edição sem new_string (falha fechada), replace_all | passou |
| Bash que escreve no pedido recusa (19 casos: sed, redireção, tee, python, perl, awk, cp, mv, ln, dd, truncate, rm, rm -r, find -delete, git checkout) | idem | pasta `pedidos` inteira, cd antes do caminho | passou |
| Mesma recusa na sessão do Forge (7 casos, trava) | test_na_sessao_do_forge_vale_como_trava | `rm -r docs` e `find docs -delete` | passou |
| Acrescentar, ler, gravar fora seguem livres (12 + 2 na sessão do Forge = 14 controles) | test_acrescentar_ler_e_gravar_fora_seguem_livres e o controle da sessão do Forge | pedido sem linha protegida, replace_all fora da linha, fora de docs/pedidos | passou |

Contagens conferidas por import: ABUSOS 27, sessão do Forge 7 (5 + `rm -r docs` + `find docs -delete`), controles 14 (LIVRES 12 + `edit-acrescenta` e `mv-para-docs`). Batem com o brief.

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 41d07b8036ff... --modulos test_historico_sem_remover_selo`): `vermelho: base=41d07b8036ff head=91ca41499d8a`; os dois testes de recusa `H=ok · B=falha · prova (asserção)`; o de controles `H=ok · B=ok · não prova (passa na base)`, esperado, pois os controles guardam o que já era livre.
- Mutantes (`bin/forge-mutante` nas duas specs, HS-M1 a HS-M16, `--processos 4`): `forge-mutante: pedido=v048 rev=91ca41499d8a` e os 16 `morreu` (HS-M1 a HS-M16), nenhum sobrevivente, nenhum sem veredito. Um mutante por linha de guarda do diff: regex, `linhas_protegidas`, `texto_do_pedido`, `pedidos_no_alvo`, `remove_linha_protegida`, os três ganchos (`checar_escrita`, `checar_texto`, `checar_remocao`) e o `sai` do `mv`.
- Usos legítimos (sonda pelo mesmo fixture do hook, Bash): `forge-check anotar` com o pedido na linha, `forge-check brief gerar`, `forge-check fechar`, `git add` do pedido e `cat | grep` passam (exit 0). O `anotar` e o arquivamento gravam pelo processo do `forge-check`, fora do alcance do hook, e a linha de `anotar` só acrescenta, então os dois usos seguem livres. O A1 pede que isso vire controle.
- Não rodei a bateria inteira (CI do head, acima).
