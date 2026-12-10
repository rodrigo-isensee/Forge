---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4
commit: 495f6eff38469c1c8219de6c93038a8018800c44
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: release-0.49.4 (leva inteira da 0.49.4 contra a main, E2.4)

Escopo: `origin/main..495f6eff` (base de merge cb5bf17b, 151 commits, 105 arquivos), os 15 itens do `CHANGELOG.md` [0.49.4], o #1328 (pareceres da promoção da 0.49.3) e o #1342 (marca). A marca só toca os 2 `plugin.json` (0.49.4, `.claude-plugin/plugin.json:3` e `dev/.claude-plugin/plugin.json:3`), o `CHANGELOG.md` e os fragmentos apagados (`changelog.d/` fica só com o `README.md`). Em `.github/`, só o modelo do PR (`.github/pull_request_template.md:13-17`, duas seções opcionais em comentário). Nenhum workflow nem dependência. Li o diff inteiro dos controles: `hooks/recibo.py`, `scripts/jarvis-forge`, `tests/catraca.py`, `bin/forge-check`, `bin/forge-copia`, `bin/forge-testes` e `bin/forge-mutante`. Os 18 pareceres de segurança da leva em `docs/security/` dizem `parecer: aprovado`.

- ci: 495f6eff38469c1c8219de6c93038a8018800c44 verde

Gatilhos: hooks (`recibo`), execução de ferramenta da fábrica fora do sandbox ao fechar a sessão (`jarvis-forge`, `forge-copia varrer --apagar`), catraca (`tests/catraca.py`), conferência da entrega e `proximo` (`forge-check`), cobertura de mutação (`forge-mutante`)

## Achados

## Sondas

## Detalhe dos achados
**PRs com o rótulo `afrouxa-regra` (1327, 1324, 1320, 1332, 1336, 1338).** Conferi no diff e nenhum deles abre caminho novo:
- #1327 (`bin/forge-copia:249-253`): muda só o texto da recusa da worktree, conforme `existe(".", ref)`. Continua rc 1, e o `update-ref` com valor antigo vazio continua atômico.
- #1324 (`skills/qa-testing/SKILL.md`): exige uma condição a mais no parecer de velocidade e de E2E. Não é código.
- #1320 (`bin/forge-check:6538`): `--topo` só muda a posição da linha, e `min(...)` não deixa passar do fim da tabela. As recusas e a escrita (trava, sem seguir link, `os.replace`) não mudam.
- #1332 (`bin/forge-check:9318`, `:9740`): a regra afrouxada vale só para a origem, isto é, o primeiro `Depende de:` de um pedido cujo id casa por inteiro com `release-\d+\.\d+\.\d+` (`fullmatch`). As outras dependências continuam exigindo Pronto. Nenhum portão lê o `proximo`, e o `forge-fechar` mantém as próprias conferências.
- #1336 (`bin/forge-check:12209`, `:12446-12470`): só o texto das recusas muda. O nome da branch e o `--base-sha` saem por `nome_seguro(sem_controle(...))`, e a ref padrão é uma constante. O rc, o `resultado: não cumpriu` e o estado `erro` não mudam.
- #1338 (`tests/catraca.py:2452`): `conferir_publicacao` ainda não tem chamador (o grep só a acha nos testes). Toda forma inesperada sai como `ValueError`, ou seja, falha fechada. A1 a A7 do item estão cobertos em `docs/security/v049-catraca-autoria-pura.md`.

**Outros controles.**
- `hooks/recibo.py:24-26`: `sem contagem` só entra no lugar do N. A linha esperada vem do resultado real da chamada `forge-contador --quadro` (o `tool_use_id` está em `chamadas`), e o agente não consegue forjar esse resultado. O recibo antes do Agent já aceitava qualquer N, então a força do controle é a mesma. `tests.test_hook_recibo`: 58 testes, OK, rodado aqui.
- `scripts/jarvis-forge:121-146`, `:374`: a limpeza roda fora do sandbox com `python3 -I` e a `forge-copia` da cópia vigente, que o sandbox não pode gravar. O A1 do item está fechado. `FORGE_LIMPEZA` e `FORGE_LIMPEZA_TETO` são validados antes de abrir. A sessão termina com o rc do claude. Os nomes que a `forge-copia` imprime saem com `!r`, sem byte de controle no terminal. `tests.test_jarvis_forge_limpeza`: 13 testes, OK, rodado aqui.
- `bin/forge-mutante:800-841`: os regex da guarda YAML usam quantificador possessivo, e o A8 do item (ReDoS) está fechado com medida. A mudança só aumenta os casos que contam no rc e não executa nada do diff.
- `bin/forge-testes:731-732`, `:789-790`: o corte só ganha teste. `roda_git` só lê arquivos de `bin/`, `hooks/` ou `scripts/`.

**Cartão fora do delta (G1.2, não bloqueia).** O cartão de `docs/security/v049-limpeza-jarvis-forge.md` (rodada 1, commit 5f1e5ef2) não está no `KANBAN.md` (busquei `lixo` e `varrer`). Pelo que li, `bin/forge-copia:604-618` (`terminar_lixo`) apaga a sobra do `.lixo/` sem uma terceira conferência. A função já existe na `main` (`origin/main:bin/forge-copia:599`), mas o teto do `jarvis-forge` torna rotineiro o corte entre o rename e a conferência seguinte. Efeito: pode apagar uma cópia que sujou dentro da área do sandbox. Não há escrita fora dele nem ganho de privilégio, por isso fica como baixa. Correção mínima: no `.lixo/`, usar o nome `pendente-*` até a conferência terminar, e fazer o `terminar_lixo` devolver o `pendente-*` ao nome original em vez de apagá-lo. Esforço P. Dono: `tech-lead`. Peço ao Jarvis que abra o cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff `origin/main...495f6eff` e, com `FORGE_SUITE_PROCS=1`, um módulo de cada vez: `tests.test_hook_recibo` e `tests.test_jarvis_forge_limpeza`. Não rodei a suíte nem mutação local. A suíte vale pelo CI de push da `develop` no 495f6eff (run 48190989177, `success`). gitleaks, osv-scanner, semgrep, zizmor e actionlint estão fora do PATH (lacuna registrada). A leva não toca workflow nem dependência.
