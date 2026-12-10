---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-medida-codigo-link
commit: 01921fe26f4574c75e2e405d86536a3d595da80a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1274, MEDIDA-DE-CODIGO-ESCAPA, revalidação E1.695)

Volta 1, só no delta: `forge-check parecer delta` sobre `14d47846..01921fe2`; no domínio, `bin/forge-check` (as duas chamadas de `contagens_do_intervalo`) e `tests/test_fechar_corte.py`. A rodada anterior fica no git. CI do head 01921fe2: suíte (10 partes), bateria, catraca, instalação e teto de pulados verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono.

## Gatilhos
Gatilhos: controle do Forge (medida do teto H1 e catraca do PR)

## Estado dos achados anteriores
- A1 (bloqueante): corrigido. `bin/forge-check:2748` define `--ignore-submodules=none`, usado no `--numstat` (2756) e no `--raw` (2767); o único caminho de medida (abertura, volta, `pr`, `pronto`, catraca e `forge-fechar:1883`) passa por essa função. Teste: `test_gitlink_com_ignore_all_no_gitmodules_recusa` (tests/test_forge_tamanho.py) e `test_marca_com_gitlink_sai_com_a_linha_de_teto` (tests/test_fechar_corte.py), os dois rodados aqui: OK.

## Conclusão do delta
Não sobra outro jeito de esconder o gitlink da medida: a opção de linha de comando vence `.gitmodules`, `submodule.<nome>.ignore` e `diff.ignoreSubmodules` em qualquer nível de configuração (git 2.53, sondas abaixo), e as variáveis `GIT_*` herdadas já são removidas pelo `git()` (`bin/forge-check:646`), o que fecha o `GIT_CONFIG_*` do ambiente.

## Sondas
- S1 · no head: .gitmodules path=vendor/lib ignore=all, gitlink 160000 em vendor/lib; contagens_do_intervalo(base, HEAD, tres_pontos, estrito, modos) e linhas_de_codigo · espera: gitlink marcado, 151 · obtido: gitlink marcado, 151 (bin/x também)
- S2 · S1 mais git config diff.ignoreSubmodules all · espera: 151 · obtido: 151 (vendor/lib e bin/x)
- S3 · S1 mais git config submodule.lib.ignore all · espera: 151 · obtido: 151
- S4 · S1 com S2 e S3 juntos, e as duas chaves no ~/.gitconfig (HOME trocado) · espera: 151 · obtido: 151
- S5 · classes_do_intervalo (chamada vizinha sem a opção, fora do delta) com o gitlink em docs/lib e ignore=all · espera: codigo · obtido: codigo para .gitmodules e docs/lib (falha fechada)

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas locais em repositório descartável no scratchpad, chamando o módulo do head. Varreduras não usadas (sem dependência, segredo nem workflow no delta).
