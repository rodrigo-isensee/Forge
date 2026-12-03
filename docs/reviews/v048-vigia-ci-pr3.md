---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-ci-pr3
commit: a9a2652e4360dd873ec8d81c6fadd2f6241d2244
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, vigia do CI grava o batimento (O6 PR-3), 1ª rodada

E14.1331 (tech-lead): [branch melhoria/v048-vigia-ci-pr3] review da 1ª rodada do PR 1132, só o diff contra a develop (268766ea..0d5f9f37).

## Achados
- A1 (bloqueante) bin/forge-vigiar-ci:73 · unlink do temporário no except sem guarda: com `.forge/run` arquivo, ele levanta NotADirectoryError e o vigia cai com traceback e rc 1 em vez de `fim=MERGED` (S1), contra a linha 15. Sugestão: try/except OSError no unlink, como gravar_prs_abertos, com teste e mutante.
- A2 (recomendado) bin/forge-vigiar-ci:67 · gravar_batimento repete gravar_prs_abertos (bin/forge_estado.py:113: gravar_json, chmod 0600, limpeza do temporário); a divergência já gerou o A1. Sugestão: um gravador comum no forge_estado, usado pelos dois.
- A3 (recomendado) bin/forge-vigiar-ci:69 · `import vigia` depende de o caminho_do_batimento ter deixado o módulo em sys.modules (acoplamento implícito; o M5 só morre por ModuleNotFoundError). Sugestão: `forge_estado.vigia().gravar_json`, explícito.

## Sondas
- S1 · repo git com `.forge/run` arquivo regular, gh falso com state MERGED, `python3 -I bin/forge-vigiar-ci 123 --intervalo 0` · espera: `fim=MERGED` e rc 0, sem gravar · obtido: traceback NotADirectoryError em `.forge/run/vigia-ci.json.8.tmp` e rc 1

## Verificação
- Lido: bin/forge-vigiar-ci (caminho_do_batimento, gravar_batimento, a chamada no laço), tests/test_vigiar_ci.py (classe Batimento e a extração ComGhFalso), tests/mutantes/v048-vigia-ci-pr3.json, changelog.d/v048-vigia-ci-pr3.md; contra hooks/vigia.py:705 (lista_de_prs), hooks/agentes.py:947 (arquivo_de_estado) e hooks/_comum.py:2574 (gravar_json).
- Fora dos achados: sem rede no hook (ADR 0003): só a ferramenta grava, o hook lê depois; caminho pelo mesmo dono do `prs-abertos.json`; fora de repositório, sem git e sem pasta de estado seguem sem gravar e sem mudar a saída (testes e M1 a M3 provam). Teste com subprocesso usa `-I`, ambiente limpo e `GIT_CEILING_DIRECTORIES`.
- Tamanho (H1): 34 linhas de código no bin, um comportamento; dentro do teto.
- Testes do item: `python3 -m unittest tests.test_vigiar_ci`, 23 testes, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-vigia-ci-pr3.json --processos 1`, M1 a M5 morreram (M3 por erro); `--cobertura --base 268766ea`, guardas das linhas 56, 63 e 117 cobertas. A guarda nova pedida pelo A1 precisa de mutante próprio.
- CI do head lido em `gh pr checks 1132` (run do Revisar-sha concluído com sucesso; head atual c0dfc062 só soma docs/security/).
- ci: 0d5f9f371c2fe65768a8b559988290be7abbf2ac verde

## Parecer da 1ª rodada
Reprovado pelo A1: defeito provado pela S1; a falha de gravação do batimento, que o contrato manda ficar calada, derruba o vigia e troca o veredito do CI por traceback. Correção de uma linha (try/except OSError no unlink), com teste do ramo (`.forge/run` arquivo) e mutante. A2 e A3 viram cartão se não entrarem na volta.

## Revalidação (volta 1)
E14.1353 (tech-lead): revalidação no head a9a2652e. Delta lido: `forge-check parecer delta docs/reviews/v048-vigia-ci-pr3.md`, intervalo 0d5f9f37..a9a2652e; no domínio, bin/forge-vigiar-ci, bin/forge_estado.py, tests/mutantes/v048-vigia-ci-pr3.json e tests/test_vigiar_ci.py.
- A1 resolvido: bin/forge_estado.py:131 guarda o unlink do temporário com try/except OSError; o teste test_pasta_de_estado_arquivo_sai_com_o_veredito reproduz a S1 (`.forge/run` arquivo) e afirma `fim=MERGED`, rc 0, stderr vazio e o arquivo intacto; o M6 morre.
- A2 resolvido: gravar_privado (bin/forge_estado.py:123) é o gravador comum, usado por gravar_prs_abertos e gravar_batimento; a guarda de pasta do gravar_prs_abertos segue igual (tests.test_hook_vigia_f4 verde).
- A3 resolvido: forge_estado() (bin/forge-vigiar-ci:50) carrega o módulo de forma explícita; o `import os` sem uso saiu; o M7 cobre a guarda do sys.path.
- Testes do item: `python3 -m unittest tests.test_vigiar_ci tests.test_hook_vigia_f4`, 70 testes, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-vigia-ci-pr3.json --processos 1`, M1 a M7 morreram (M3 e M7 por erro); `bin/forge-mutante --cobertura --base 0d5f9f37`, a guarda nova da linha 53 coberta pelo M7.
- CI lido em `gh pr checks 1132`: run 46861053885 no head a9a2652e, suíte 1/10 a 10/10, passos, verificações longas, instalação e teto de pulados verdes.
- ci: a9a2652e4360dd873ec8d81c6fadd2f6241d2244 verde

## Parecer
Aprovado: os três achados da 1ª rodada foram corrigidos na volta 1, com teste do ramo de falha e os mutantes M6 e M7; nada novo no delta.
