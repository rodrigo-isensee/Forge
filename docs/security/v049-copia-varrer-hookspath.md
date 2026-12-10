---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-hookspath
commit: 756f4759b277d0ec7c553f3c2b27073eeb3010d2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: forge-copia varrer aceita core.hooksPath=.githooks exato (PR 1390, E1.1432)

Escopo: PR 1a do PARECER-NEUTRALIDADE-NO-ENVIO, head `756f4759`, base `261ce0da`. Diff: `bin/forge-copia` (+8/-3), `tests/test_forge_copia_varrer.py` (+19), `tests/mutantes/v049-copia-varrer-hookspath.json`, fragmento do changelog.

Gatilhos: config-do-git, controle de limpeza de cópias (COPIA-VARRER-SECO A7, afrouxado).

- ci: 756f4759b277d0ec7c553f3c2b27073eeb3010d2 verde (`gh pr checks 1390`: tudo `pass` ou `skipping`; só `bateria (espera parecer)` pendente, à espera deste parecer)
- mutação oficial: `/root/.forge-contrib/mutante-1390.log`, M1 a M5 mortos (`bin/forge-copia:527`, `:529`, `:533`)

## Conferência
- **Só o valor único e exato sai.** `bin/forge-copia:527-528` junta todo `core.hookspath` de escopo `local` ou `worktree` (a chave vem em minúscula do `--list`; sem seguir include, `:521`); `:533` faz a cópia ficar se a lista não for exatamente `[".githooks"]`. Outro valor, prefixo, `./.githooks`, `.githooks/`, maiúscula, espaço, `..`, dois valores diferentes e dois iguais ficam (`tests/test_forge_copia_varrer.py`, `test_hookspath_fora_do_valor_exato_fica`; M2, M3, M4 mortos). Chave sem valor (`[core] hooksPath` sozinho) dá valor vazio e também fica. O `core.hookspath=/dev/null` do próprio `BLINDADO` tem escopo `command` e não entra na lista.
- **O resto do A7 fica.** A lista positiva `CONFIG_PERMITIDA` (`:84-86`) não mudou; o `if` virou `elif` só para a chave `core.hookspath` (`:529`), e toda outra chave fora da lista ainda faz a cópia ficar antes de qualquer outro git (`test_a7_config_fora_da_lista_fica_antes_de_qualquer_git`, M5 morto). `include.*`, `includeIf.*`, `core.fsmonitor`, `core.sshCommand` e afins seguem barrados.
- **O afrouxamento é real**, e pequeno: antes, qualquer `core.hookspath` local fazia a cópia ficar; agora o clone com `.githooks` (o que o PR 1b grava) passa às outras condições (nome protegido, origin igual, worktree do mesmo comum, uso recente, sujeira, fim do item, agente vigente) e pode ser apagado.
- **O risco que sobra é baixo e não explorável.** Nada da cópia roda: todo git do caminho do `varrer` leva `BLINDADO` (`-c core.hooksPath=/dev/null`, `:88`), que vence a config local. Confere-se em `config_da_copia` (`:555-556`, `:669`), `avaliar` (`:422`), `uso_recente` (`:507`) e `remover` (`:695`, `:702`, este com `env -i` e `GIT_DIR` do comum), e a sujeira roda pela sombra. As chamadas sem `BLINDADO` (`:185-237`, `:837`) são do `clone`, não do `varrer`. A defesa em profundidade que se perde (a cópia com `hooksPath` sair antes do primeiro git) já não cobria o `.git/hooks` padrão, que sempre dependeu só do `BLINDADO`. O apagar sem querer segue coberto pelas condições de sujeira, origem e uso recente, que não mudaram. Ataques A1 a A7 de `security-engineer-302`: só o A7 é do 1a; os testes que ele pedia (`./.githooks`, `.githooks/`, `.GITHOOKS`, ` .githooks` e dois valores) estão no PR. O A1 a A5 são do 1b.

## Riscos aceitos e ferramentas
Sem risco aceito. O afrouxamento de COPIA-VARRER-SECO A7 está no título do PR (`[afrouxa-regra: ...]`); o aceite do rótulo é do dono (`R-DECISAO`). Ferramentas: git, gh e leitura estática. A sonda local do formato de `git config --list -z` com `core.hooksPath` foi barrada pelo hook `conformidade` (`R-VERIFY`) e não foi contornada; a cobertura vem dos testes do PR, que rodaram no CI.
