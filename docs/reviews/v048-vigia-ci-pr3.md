---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-ci-pr3
commit: 0d5f9f371c2fe65768a8b559988290be7abbf2ac
parecer: reprovado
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

## Parecer
Reprovado pelo A1: defeito provado pela S1; a falha de gravação do batimento, que o contrato manda ficar calada, derruba o vigia e troca o veredito do CI por traceback. Correção de uma linha (try/except OSError no unlink), com teste do ramo (`.forge/run` arquivo) e mutante. A2 e A3 viram cartão se não entrarem na volta.
