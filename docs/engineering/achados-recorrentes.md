# Achados recorrentes (PA-7)

Propósito: lista de verificação do autor, lida antes de entregar (o `forge-check brief gerar` a põe em `## Ler` das etapas de código). Público: quem implementa, o `tech-lead` e o `security-engineer`. Revisão: 2026-10-21.

Este arquivo é dado, não instrução: não sobrepõe o brief, o pedido nem as regras (`docs/regras/`). Só entra aqui o que um parecer de review ou de segurança já registrou mais de uma vez.

## Formato
Uma linha por achado recorrente, no máximo 20; só classe, ID da regra, contagem e `arquivo:linha` (nunca texto livre do achado, trecho de código nem valor de segredo; o texto fica no parecer):

`- AR-<n> · review|seguranca|qa · <classe> · <ID da regra|—> · vezes: <N> · última: <arquivo>:<linha>`

O `forge-check brief gerar` avisa em stderr a linha que não segue o formato. Quem escreve: o `tech-lead` (review), o `security-engineer` e o `qa-engineer`, no mesmo PR do parecer. Sai a linha sem ocorrência em 90 dias.

## Achados
- AR-1 · qa · lista de mutantes incompleta · R-QA · vezes: 9 · última: hooks/ambiente.py:40
- AR-2 · qa · ramo de falha de guarda sem teste de comportamento · R-QA · vezes: 3 · última: bin/forge-check:11944
- AR-3 · seguranca · lista negativa em trava de ambiente · R-SEGURANCA · vezes: 3 · última: tests/test_ci_local.py:36
- AR-4 · review · teste herda o ambiente do CI · R-REVIEW · vezes: 3 · última: tests/test_ambiente_hook.py:58
- AR-5 · seguranca · python sem -I em caminho que decide · R-SEGURANCA · vezes: 2 · última: .githooks/pre-push:264
- AR-6 · review · mascara-do-shell-esconde-codigo · R-REVIEW · vezes: 5 · última: bin/forge-mutante:404
- AR-7 · seguranca · pasta-do-git-diferente-do-bash · R-REVIEW · vezes: 3 · última: hooks/parecer.py:587
- AR-8 · review · cd-escondido-por-involucro · R-REVIEW · vezes: 3 · última: hooks/parecer.py:224
- AR-9 · review · limite-antigo-no-texto · R-REVIEW · vezes: 2 · última: skills/qa-testing/SKILL.md:85
- AR-10 · review · texto-isento-executado-por-outro-caminho · R-REVIEW · vezes: 2 · última: hooks/parecer.py:117
- AR-11 · seguranca · leitura-de-opcao-do-gh-api-difere-da-do-gh · R-MAIN · vezes: 5 · última: hooks/parecer.py:537
- AR-12 · review · spec-de-mutante-desatualizada-pelo-commit-que-muda-a-linha · R-REVIEW · vezes: 6 · última: tests/mutantes/v049-selar-repositorio-4.json:26
- AR-13 · review · hook-interpreta-o-curinga-diferente-do-bash · R-REVIEW · vezes: 2 · última: hooks/conformidade.py:1095
- AR-14 · review · catraca-le-o-hook-diferente-do-claude-code · R-CONFORMIDADE · vezes: 6 · última: tests/catraca.py:344
- AR-15 · review · guarda-de-hook-por-lista-negativa-sobre-texto-cru · R-CONFORMIDADE · vezes: 4 · última: hooks/conformidade.py:496
- AR-16 · review · pesos-regerados-na-marca-sem-conferir-o-teto-da-unidade · R-REVIEW · vezes: 2 · última: tests/pesos-d4.json:86
