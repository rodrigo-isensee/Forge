---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-ci-pr3
commit: a9a2652e4360dd873ec8d81c6fadd2f6241d2244
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1355, PR 1132, revalidação da volta 1)

Escopo: só o delta do domínio desde o parecer anterior (`forge-check parecer delta`, 0d5f9f371c2f..a9a2652e4360): `bin/forge-vigiar-ci` e `bin/forge_estado.py`. A rodada anterior fica no git. O batimento e o `prs-abertos.json` passam a gravar pelo `gravar_privado` (bin/forge_estado.py:123), que usa o `gravar_json` do hook (`O_EXCL|O_NOFOLLOW`, `os.replace`), faz `chmod 0600` e guarda o `unlink` do temporário num try próprio.

ci: `gh pr checks 1132` no head a9a2652e4360, run 46861053885: bateria, catraca, instalação, suíte 1-10/10 e teto de pulados `pass`; o resto `skipping` (jobs de push na develop e cobertura informativa).

Gatilhos: arquivo protegido (controle do Forge em `bin/`), escrita de estado local lido por hook.

## Detalhe
**Achados anteriores:** A1 (recomendado, bin/forge-vigiar-ci:73) fechado: o `gravar_batimento` (bin/forge-vigiar-ci:72) delega ao `gravar_privado`, cujo `unlink` está em `try/except OSError` (bin/forge_estado.py:131-134); pasta-pai sendo arquivo regular agora sai calada (sonda local abaixo).

**Delta verificado, sem achado novo:**
- Link plantado no destino: o `os.replace` troca o link sem segui-lo; o alvo do link fica intacto e o arquivo sai regular `0o100600`.
- Link plantado no temporário `<nome>.<pid>.tmp`: removido antes e barrado pelo `O_EXCL|O_NOFOLLOW` (hooks/_comum.py:2577-2579); o alvo fica intacto e não sobra temporário.
- Permissão: o `chmod 0600` segue o `replace` nos dois chamadores; a janela com o modo da umask é a mesma já aceita (pasta de estado `0700`, conteúdo não sensível).
- Import: `forge_estado()` (bin/forge-vigiar-ci:50) põe no `sys.path` só a pasta resolvida do próprio script, sem duplicar; nada vem da entrada. O `import os` saiu e não há mais uso de `os.` no arquivo.
- `gravar_batimento` só é chamado com caminho não nulo (bin/forge-vigiar-ci:118), isto é, depois de o `forge_estado`/`vigia` já ter carregado no `caminho_do_batimento`.

Sondas locais (scratchpad, fora do repositório): link no destino (alvo `x` continuou `x`, destino regular `0o100600`); link no temporário (alvo `y` intacto, sem sobra); pasta-pai arquivo regular (calado); pasta ausente (calado). Pasta sem escrita não é provável como root nesta estação (a escrita passa); o caminho do erro é o mesmo `except OSError`.

## Riscos aceitos e ferramentas
Sem risco aceito. Testes rodados localmente: `tests.test_vigiar_ci` (24, OK). Ferramentas de varredura de segredos, SAST e workflows ausentes do PATH desta estação (lacuna registrada; nada instalado, `R-CUSTO`); o delta não toca workflow nem dependência.
