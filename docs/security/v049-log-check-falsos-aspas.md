---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-falsos-aspas
commit: 76c8b27c6a4a88cb407ed0f5430932f3d29d2590
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (LOG-CHECK-FALSOS-ASPAS, PR 1471)

Etapa E1.2086, brief v049-security-engineer-451, head 76c8b27c, base d0bece24. Primeira rodada, com a lista completa. O head remoto 61695b13 só soma o parecer de review. `tests/` e `bin/` são iguais aos do 76c8b27c.

- ci: 76c8b27c6a4a88cb407ed0f5430932f3d29d2590 verde

## Gatilhos
Gatilhos: nenhum

O diff toca só `tests/test_fechar_log_check.py` (os falsos `chmod` e `check-lento`) e o fragmento `changelog.d/v049-log-check-falsos-aspas.md`. O módulo não aparece em `tests/catraca.py`, em `tests/config.json` nem em `hooks/conformidade.json`. Não há código de produção, `.github/`, dependência nem segredo no diff.

## Achados

## Sondas

## Detalhe dos achados
Não há achado de segurança. O que li:

- O falso `chmod` (`tests/test_fechar_log_check.py:105`) e o falso `check-lento` (`tests/test_fechar_log_check.py:165`) levam o caminho ao script do shell por `shlex.quote`. É a forma correta: o valor vira um argumento só, sem expansão e sem quebra em espaço ou aspa. Os dois caminhos ficam sob o `self.tmp` do próprio teste, e nenhum vem de entrada externa. Os falsos só entram no PATH ou no ambiente do subprocesso do teste, e o `bin/forge-fechar` não muda.
- O `check-lento` executa uma cópia fiel do `check` (`shutil.copy2`, linha 164) numa pasta com espaço. Não usa um nome com espaço, porque `exec .../check com espaço` sem aspas rodaria o `check` original por acaso. Com isso, o falso continua tão estrito quanto antes. O falso `chmod` mantém o nome exato e repassa `"$@"` ao `/bin/chmod`. A propriedade de segurança que o teste prova (FECHAR-TOCTOU: o chmod age sobre `.` já aberto, e não sobre o caminho) continua igual.
- Estes eram os dois pontos de robustez que o parecer de segurança do PR 1469 deixou como cartão sem caminho de ataque. O PR os fecha.
- Mutante à mão, porque o forge-mutante recusa arquivo de teste. Tirei o `shlex.quote` do registro (linha 105): ERROR em `test_o_chmod_da_pasta_do_log_age_sobre_a_pasta_ja_aberta_e_nao_sobre_o_caminho`. Tirei o `shlex.quote` do alvo (linha 165): FAIL em `test_fechamento_grava_uma_linha_subida_por_passo_e_a_do_6_com_merged`. Os dois morrem. Restaurei a árvore e conferi que ficou limpa.

Verificação: no head, rodei só o módulo afetado, e os 12 testes passaram. A suíte inteira roda no CI verde do mesmo sha (run 49236508049).

## Riscos aceitos e ferramentas
Não há risco aceito. As ferramentas de varredura de segredos, SAST e workflows não estão no PATH desta estação, o que fica registrado como lacuna. A leitura foi manual, sobre um diff só de teste.
