---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-config-da-copia
commit: 5e029e594bca225d77afa753ad3be1856e5d0cc6
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052-limpar-config-da-copia (PR 1805, E900.473, volta)

- ci: 5e029e594bca225d77afa753ad3be1856e5d0cc6 verde

Afrouxamento real: não. A volta só esconde mais no texto impresso e acrescenta uma conferência que faz a cópia ficar. Comparado com a develop, nada que ficava passa a sair, e o `BLINDADO` não mudou.

Reavaliação do delta `0afc17349..5e029e594`. Os bloqueantes das três revisões estão fechados. A volta não abriu defeito. O que o parecer anterior (head `cdcfcfa6d`) aprovou segue valendo e não foi refeito.

## Achados
- A1 (recomendado) bin/forge-copia:147 · segue aberto, sem cartão no quadro: chave que não roda programa segura a cópia no `limpar`, até nome e e-mail que o `bin/forge-novo-projeto` grava; toda worktree desse projeto fica. Abrir cartão para rever a lista.

## Fechamento do que barrou
| Origem | Achado | Como fechou | Prova que cai sem o conserto | Resultado |
|---|---|---|---|---|
| QA e segurança | endereço no nome da chave | `***` na parte com endereço | os dois `..._esconde_o_endereco_no_nome_da_chave` | fechado |
| QA e review | J4 e J5 não provavam a proteção | a config entra antes da `sujeira` | J4 e J5, cada um sozinho (sonda S1) | fechado |
| QA | nome de stack no parecer de segurança | trocado por "o autor" | teste de neutralidade, na suíte do CI | fechado |

## Recomendados do parecer anterior e das outras revisões
| Item | Situação |
|---|---|
| QA, motivo pouco claro (baixo) | fechado: diz que nada se perdeu e o que fazer, e não manda mais listar a config com os valores |
| QA, lista que segura demais (baixo) | aberto, é o A1 acima; vira cartão (`R-QA`) |
| Review, valor de `core.hookspath` no `varrer` | fechado, sai sem o valor nos dois comandos |
| Review, documento do fechamento | fechado, `docs/fechamento-integrador.md` diz a causa e a saída |
| Review, `yield` dentro do `subTest` | fechado |
| Segurança, config posta durante o `gh`, antes da busca | fechado, com teste no clone e na worktree |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Motivo sem valor | `test_o_motivo_diz_a_chave_e_nunca_o_valor` | `limpar` e `varrer --seco` | passou |
| Motivo sem endereço no nome da chave | os dois testes de endereço e a sonda S2 | `://`, `@`, maiúsculas, `include` condicional | passou |
| Chave sem endereço sai inteira | `test_a7_config_fora_da_lista_fica_antes_de_qualquer_git` e sonda S2 | `filter.f.clean` | passou |
| Config posta antes da busca na rede | `test_config_posta_antes_da_busca_no_clone` e `..._na_worktree` | clone e worktree | passou |
| Proteções do `BLINDADO` seguem provadas | J4 e J5 | `core.fsmonitor`, `log.showSignature` | passou |

## Sondas
- S1 · cópia descartável do head: tirar `core.fsmonitor=false` ou `log.showSignature=false` do `BLINDADO` e rodar só o J4 ou só o J5 · espera: falha · obtido: sem a remoção os dois passam; com cada remoção o teste correspondente dá `FAILED (failures=1)`
- S2 · em brinquedo, `limpar --seco` com sete chaves fora da lista, seis com endereço ou usuário levando um valor falso · espera: rc 2, sem o valor · obtido: rc 2 nas sete, valor em nenhuma; `filter.f.clean` sai inteira

## Execução
- CI do head: check-runs concluídos em sucesso ou pulados, com a suíte nas 10 partes e a mutação da spec do pedido; só `bateria (espera parecer)` está pendente.
- Simulação de merge com a develop `05590b8c4`: sem conflito.
- Mutantes: `bin/forge-mutante --cobertura --base cdcfcfa6d` lista as três condições mudadas como `coberta`. A rodada local não executou nas três tentativas (CPU estrangulada no cgroup); o job de mutação do CI rodou a spec do pedido e os 14 mutantes morreram.
- Observação: se a config muda entre o `gh` e a busca, a cópia fica com o motivo "commit fora da origem"; a rodada seguinte mostra o motivo da config. Janela curta, sem perda.

Vermelho antes do verde (`bin/forge-testes --vermelho`, base no head do parecer anterior):

```
vermelho: base=cdcfcfa6d5bc head=5e029e594bca módulos=test_forge_copia_varrer,test_fechar_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-limpar-config-da-copia.md, docs/fechamento-integrador.md, docs/qa/v052-limpar-config-da-copia.md, docs/reviews/v052-limpar-config-da-copia.md, docs/security/v052-limpar-config-da-copia.md
mantidos no HEAD: tests/mutantes/v052-limpar-config-da-copia.json, tests/test_fechar_git_neutro.py, tests/test_forge_copia_varrer.py
tests.test_fechar_git_neutro.Teste.test_o_motivo_do_fechamento_esconde_o_endereco_no_nome_da_chave · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_varrer.ConfigDaCopia.test_config_posta_antes_da_busca_na_worktree · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_varrer.ConfigDaCopia.test_config_posta_antes_da_busca_no_clone · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_varrer.ConfigDaCopia.test_o_motivo_diz_a_chave_e_nunca_o_valor · H=ok · B=falha · prova (asserção)
tests.test_forge_copia_varrer.ConfigDaCopia.test_o_motivo_esconde_o_endereco_no_nome_da_chave · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=181; prova (asserção)=5
```
