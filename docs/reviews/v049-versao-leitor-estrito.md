---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-leitor-estrito
commit: af759e41004333c076d9fa89bf44e470334ce2ee
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (E1.3398), PR 1661, leitor estrito da sessão em curso (PR-1e1), volta 2

Delta lido: `2ca664dc..af759e41` fora dos pareceres: `bin/forge-check`, o fragmento, a spec `-7` e o módulo de teste. O resto do parecer anterior (E1.3384, head `2ca664dc`) segue valendo.

- ci: af759e41004333c076d9fa89bf44e470334ce2ee verde
  - Run 51139443359: suíte 1 a 10, verificações longas, passos, instalação, teto de pulados e as 7 partes da mutação, todos `pass`. Pendentes só `bateria`, que espera o parecer, e `catraca`, que espera o rótulo do dono.
- Teste do item, rodado aqui: `python3 -m unittest tests.test_forge_check_sessao_em_curso` dá `Ran 33 tests`, `OK`.
- Mutantes: 8 novos na spec `-7`, 56 no total. `bin/forge-mutante --conferir --base 11c37902` diz que o trecho de cada spec está no lugar. Não rodei mutação aqui: quem a prova é o CI, verde nas 7 specs.

## O que o delta traz
- **`failIfUnavailable` e `excludedCommands`:** no `settings.json`, a primeira tem de ser `true` e a segunda, ausente ou lista vazia. No `settings.local.json`, a chave ausente não muda nada e a presente segue a mesma exigência.
- **`disableAllHooks`:** ausente ou `false` nos dois arquivos. Fica em `registros_do_doutor`, ao lado de `hooks_desligados`, que é o lugar certo: as duas dizem se o doutor rodou.
- **Forma ausente ou de tipo errado:** sondei as três chaves nos dois arquivos com `null`, `0`, texto e lista (e `1` ou objeto vazio, conforme a chave). Verdadeiro só saiu com o valor exigido; `sandbox: null` no local dá falso. `failIfUnavailable` ausente no `settings.json` dá falso, pelo teste novo.
- **Simplicidade:** uma linha de guarda por arquivo, no estilo das vizinhas. As duas leituras do par de chaves diferem no padrão da chave ausente, então juntá-las não simplificaria.
- **Tamanho (H1):** no PR inteiro, +97 em `bin/forge-check` e 1 linha trocada em `bin/forge-testes`, abaixo de 150.
- **Sem chamador:** `prova_de_sessao_em_curso` só aparece na própria definição (`bin/forge-check:13739`). Não afrouxa.

## Achado anterior
O A1 da E1.3384 (`excludedCommands` aceito) está resolvido: as formas dele dão falso nos dois arquivos, com teste e mutante.

## Fica para o PR-1e2
Como diz o corpo do PR: a condição 2 (mesmo X.Y) e a configuração do usuário (`~/.claude/settings.json`), que a prova não lê.

## Parecer
Aprovado no head af759e41, sem achado novo.
