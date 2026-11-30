---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-auxiliar-c2
commit: 88ab1f8e9bb188e6836ab90eaf7d2b5f6ae20496
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 · FECHAR-RODA-A-COPIA-CONFERIDA (E14.510), PR #1034, 1ª rodada (E14.536)

Base-sha `ec7f8cf31cddaad0e3835808ef7d8cfba82b7faa`; diff de 7 arquivos (`bin/forge-fechar` +40/-17, testes, specs, fragmento do changelog). Um comportamento só; dentro do teto H1.

## O que foi conferido
- ci: 88ab1f8e9bb188e6836ab90eaf7d2b5f6ae20496 verde
- Run 46301939564 no Revisar-sha concluído `success` (suíte 1/5 a 5/5, python 3.14, instalação, catraca (conferência), árvore já provada). O run seguinte (46303837905) é dos commits de parecer do QA e da segurança, só em `docs/qa/` e `docs/security/`.
- Testes afetados, rodados à mão: `tests.test_forge_fechar.AuxiliarConferido`, `LimparComCopiaConferida`, `AuxiliaresPeloLink`, `LimparPeloLink` (9 testes, OK); `tests.test_fechar.Fechar.test_1c_forge_promover_sem_o_modo_de_teste_e_ignorado_com_aviso` e `tests.test_fechar_lote.Promover.test_versao_fora_da_tabela_de_promocoes_para_no_p1` (OK).
- Mutantes: `forge-mutante --processos 1 tests/mutantes/v048-fechar-auxiliar-c2.json`: M1 a M4 morreram (`bin/forge-fechar:382`, `:397`, `:398`, `:420`). Specs realinhadas: IL-M71 morreu (`:1485`); M4 de `v048-fechar-links-auxiliares` morreu (`:991`). `--conferir --base <Base-sha>`: trecho de cada spec no lugar. `--cobertura` só diz `não coberto: bin/forge-fechar` (shell não é analisado); conferi as guardas à mão: as quatro novas (`if esperado and blob != esperado`, `|| return 0`, `|| echo ausente`, `[ -n "$promover_teste" ] ||`) têm um mutante cada e teste do ramo de falha. As linhas mudadas que chamam os auxiliares já tinham mutante e seguem cobertas.
- `shellcheck bin/forge-fechar`: limpo.

## Leitura (checklist)
1. Escopo: faz o que o cartão C2 pede. Os três auxiliares são lidos uma vez e o blob é conferido contra o mesmo caminho em `develop_conferida`. Rodam esses bytes por `compile`/`exec` com `__file__` real. Blob diferente ou `ausente` não roda. Com `-I`, o `-c` e o script se comportam igual no `sys.path` (nenhum dos dois põe a pasta na frente), e `__name__ == "__main__"` se mantém. O aviso e o `--limpar` não mudam para o usuário no caso igual (`test_iguais_a_develop_rodam`, `test_forge_copia_igual_a_develop_apaga`).
2. Regras: falha fechada em todos os ramos; `R-VERIFY`/`R-FLUXO` não tocados. O ajuste em `tests/test_fechar.py:335-346` se justifica: fora do modo de teste o promover real roda e agora tem de bater com a develop do servidor; o teste publica o da fábrica e restaura o do cwd.
3. Legibilidade: `CARREGAR_CONFERIDO`/`RODAR_CONFERIDO` numa fonte só, usados pelos quatro pontos de chamada; os dois heredocs viraram o mesmo carregador.
7. Testes: cada recusa tem teste de comportamento (catraca diferente e ausente, promover diferente no 1c, forge-copia diferente no `--limpar` que preserva a cópia e sai com 3). O teste do catraca diferente mata M1 porque o disco tem o catraca real e a develop o falso: com a guarda morta, o real rodaria e o aviso sumiria.
9. Commits: dois, Conventional Commits em português, com a etapa.
12. Falsos de `git`/`gh`: os testes novos usam git real num servidor local; sem falso frouxo.

## Achados
- A1 (recomendado) bin/forge-fechar:413 · `develop_conferida` é lido do ref depois de `dela` (:412), em outra chamada: um fetch concorrente entre as duas confere os auxiliares contra um commit em que o forge-fechar não foi conferido. Leia o commit primeiro e tire `dela` de `$develop_conferida:bin/forge-fechar`; com `|| die`.
- A2 (recomendado) bin/forge-fechar:1485 · mesmo achado do A1 da segurança: a recusa do carregar some no `2>/dev/null` de `par_de_promocao` e o P1 (:1502) diz "não está na tabela de promoções". A falha é fechada, mas aponta a causa errada; repasse a saída do carregar ao `die`.
- A3 (recomendado) bin/forge-copia:45 · mesmo achado do A1 do QA e do cartão da segurança: os vizinhos dos auxiliares (`tests/neutralidade.py`, `bin/forge_disco.py`, o `bin/forge-check` chamado pelo promover) rodam do disco sem conferência. Fora do C2 (três arquivos); cartão FECHAR-VIZINHOS-CONFERIDOS.

## Sondas

## Parecer
Aprovado. O C2 está resolvido no escopo pedido: o que roda é o que foi conferido, com falha fechada nos dois ramos (blob diferente, caminho ausente). As quatro guardas novas têm mutante morto e teste de comportamento do ramo de falha. O CI do Revisar-sha está verde. Os três achados são recomendados e viram cartão depois do merge: a corrida de leitura do ref (A1), a mensagem do P1 (A2, repetido da segurança) e os vizinhos não conferidos (A3, repetido do QA e da segurança).
