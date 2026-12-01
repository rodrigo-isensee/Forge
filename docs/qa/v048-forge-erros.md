---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-forge-erros
commit: d6287dd7fb13ac2656529a8c4c2e0441fec6a959
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048, P1 do aprendizado com os erros (bin/forge_erros.py), 1ª rodada, E14.886

Escopo: só o diff contra a develop (13 arquivos; `bin/forge_erros.py` novo, `tests/test_forge_erros.py` com 21 testes, 49 mutantes em 7 specs). Sem UX nem API; as obrigações são as regras 1 e 4 do desenho de erros pela ferramenta. Passada única (`R-QA`), no mesmo head do review e da segurança.

- ci: d6287dd7fb13ac2656529a8c4c2e0441fec6a959 verde

`gh pr checks 1075` no head 459cebee (headRefOid igual): bateria (pareceres, passos, verificações longas, espera parecer, python 3.14), suíte partes 1 a 10 de 10 (python 3.12), catraca (conferência), teto de pulados, instalação e árvore já provada na develop passaram; os `skipping` são jobs só do push na develop.

Revalidação da volta 2 (head d6287dd7, delta: `bin/forge_erros.py`, `tests/test_forge_erros.py`, mutante M54): `janela()` recusa erro depois do fim da janela e até agora (A3 da segurança). Teste novo `test_erro_depois_do_fim_e_ate_agora_recusa` (sonda S3) e expectativa mudada em `test_primeira_retro_vale_do_inicio_declarado_inclusive` reconferidos.
- Vermelho: com `bin/forge_erros.py` do commit 459cebee, os dois testes caem (`FAILED (failures=4)`, subtests incluídos); com a correção, `tests.test_forge_erros` dá `Ran 26 tests ... OK`.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-forge-erros-8.json --base 459cebee5fd11acffbd5edf09f209a25a2b134c6` deu `M54 · morreu · bin/forge_erros.py:106` (e M50 a M53 mortos).
- CI: `gh pr checks 1075` no head d6287dd7 (headRefOid igual), suíte partes 1 a 10 de 10 verdes, demais verdes fora `bateria (espera parecer)` (pendente, espera o parecer).

## Achados
- A1 (recomendado) bin/forge-testes:211 · `forge-testes --vermelho --modulos test_forge_erros` dá "sem veredito" quando o módulo sob teste nasce no PR (a base não tem bin/forge_erros.py): o carregamento cai na base e não registra B; a prova ficou manual e por mutantes.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Leitura das linhas de erro só do `## Histórico`, com marca, data válida e classe | `LeituraDosErros` (formato, fora do histórico, modelo `_`, mês 13, autor ou classe fora do catálogo, `outra`) | data inválida, seção errada, classe `outra` | passou |
| Entrada não confiável: atalho de arquivo, pasta e acima do teto não são lidos | `test_pedido_como_link_vira_motivo`, `test_ler_recusa_pasta_e_arquivo_acima_do_teto` | teto exato (11 de 11) e 11 de 10 | passou |
| Regra 1: erro da janela sem linha na retro, classe fora do catálogo, autor da retro | `RetroDaPromocao` (9 testes) | início e fim inclusive, janela invertida e mal formada, versão `../../x`, pedido ilegível | passou |
| Janela parte do fim da retro anterior (exclusive); anterior é a maior versão menor e ilegível recusa | `test_janela_comeca_depois_do_fim_da_anterior`, `test_anterior_e_a_maior_versao_menor_e_ilegivel_recusa` | nomes `erros-x.md` e `erros-1.1.5.bak.md` ignorados | passou |
| Regra 4: k-ésima anotação desde o conserto, conserto zera, mesma hora conserto antes, sem classe e `outra` não contam | `Repetidos` (4 testes) | limiar 2, conserto sem hora (None) | passou |
| Linha do PR da main: com e sem anterior, falha de leitura devolve None e o motivo | `LinhaDoPrMain` (2 testes) | pedido ilegível, retro anterior ilegível, versão fora da forma | passou |
| Mapa do forge-testes e citações conhecidas | `test_reval_delta` (10 testes, local) | n/a | passou |

## Execução
- `python3 -m unittest tests.test_forge_erros`: `Ran 21 tests ... OK`; `tests.test_reval_delta`: 10 OK.
- Vermelho: `bin/forge-testes --vermelho origin/develop --modulos test_forge_erros` deu
  `vermelho: base=7cc653a3b1b7 head=003a911d28ef módulos=test_forge_erros (restrito por --modulos)`, `revertidos à base: bin/forge-testes, bin/forge_erros.py, changelog.d/v048-forge-erros.md, docs/indice-forge.md` e `test_forge_erros · sem veredito (prazo, sinal ou executor sem registro em B)`. Sem veredito não vale como vermelho; prova manual: cópia do HEAD sem `bin/forge_erros.py` e o módulo falha ao carregar (`FileNotFoundError: .../bin/forge_erros.py`), 0 de 21 passam. A prova de que cada teste prende o código está nos mutantes.
- Cobertura: `bin/forge-mutante --cobertura --base 7cc653a3...` listou só linhas `coberta`, nenhuma condição sem mutante (`base=7cc653a3... mb=7cc653a3... rev=003a911d...`).
- Mutantes: `bin/forge-mutante --processos 4 tests/mutantes/v048-forge-erros.json tests/mutantes/v048-forge-erros-{2..7}.json` (49 mutantes, 7 specs): M1 a M49, todos `morreu`, nenhum sobrevivente nem sem veredito; saída 0. Os que morreram por `(erro)` têm o controle verde.
- Abuso de entrada (atalho de arquivo, pasta no lugar de arquivo, teto de bytes, versão com `../`): coberto pelos testes acima.

## Revalidação da volta (head 459cebee, base do delta 003a911d)
Delta lido: bin/forge_erros.py (fim da janela no futuro recusa; LINHA_DA_RETRO com \w; FORA_DO_NOME saneia o nome do pedido na chave; anotação dupla deduplicada por chave), 4 testes novos em tests/test_forge_erros.py (relógio fe.agora fixo no setUp), mutantes M50 a M53 (v048-forge-erros-8.json) e M15 ajustado (v048-forge-erros-2.json). Os achados do review e da segurança desta volta estão fechados pelos testes abaixo; o A1 recomendado acima segue como cartão.
- Vermelho: bin/forge-testes --vermelho 003a911d28efc1282b218f3ee8459250dc2e2d5f --modulos test_forge_erros saiu 0: vermelho: base=003a911d28ef head=459cebee5fd1 módulos=test_forge_erros, 25 testes H=ok · B=erro · prova (API ausente), incluindo os 4 novos (test_anotacao_dupla_conta_uma_vez, test_nome_do_pedido_com_controle_sai_saneado_na_chave, test_pedido_de_nome_acentuado_casa_com_a_retro, test_fim_da_janela_no_futuro_recusa_aqui_e_na_anterior). Ressalva: a falha na base vem de fe.agora ausente no setUp; o que prende cada comportamento é o mutante correspondente.
- Mutantes: bin/forge-mutante tests/mutantes/v048-forge-erros-2.json tests/mutantes/v048-forge-erros-8.json --base 003a911d28efc1282b218f3ee8459250dc2e2d5f (base=003a911d... mb=003a911d... rev=459cebee5fd1): M9 a M16 e M50 a M53 morreu; nenhum sobrevivente nem sem veredito. M12, M14 e M15 morrem por (erro) com o controle verde.
- Suíte: as 10 partes do CI verdes no head (lista acima). Nada rerodado localmente além dos cenários.
