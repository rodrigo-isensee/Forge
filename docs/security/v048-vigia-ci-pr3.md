---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-ci-pr3
commit: 0d5f9f371c2fe65768a8b559988290be7abbf2ac
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1333, PR 1132, vigia do CI grava o batimento)

Escopo: só o diff contra a develop (base 268766eab20b), 1ª rodada. `bin/forge-vigiar-ci` (arquivo protegido) passa a gravar `vigia-ci.json` (`versao`, `gravado_em`, `alvo`) ao lado do `agentes.json`, pelo `gravar_json` do hook (temporário com `O_EXCL|O_NOFOLLOW`, `os.replace`) e `chmod 0600`; testes e mutantes em `tests/`.

ci: `gh pr checks 1132` no head 0d5f9f371c2f, run 46846803612: bateria, catraca, instalação, suíte 1-10/10 e teto de pulados `pass`; o resto `skipping` (jobs de push na develop e cobertura informativa).

## Gatilhos
Gatilhos: arquivo protegido (controle do Forge em `bin/`), escrita de estado local lido por hook.

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:73 · não explorável: a limpeza do temporário no `except` não tem try próprio; com um componente do caminho que não é pasta, o `unlink` levanta NotADirectoryError e o vigia cai com traceback, sem a linha `fim=` que a docstring promete. Envolver como em `gravar_prs_abertos`.

## Sondas

## Detalhe dos achados
**Verificado, sem achado de segurança:**
- Link plantado no destino: `os.replace` troca o link, não segue; o alvo do link fica intacto e o arquivo novo sai `0600` (sonda local: alvo com `x` continuou `x`, `vigia-ci.json` regular `0o100600`). Link no temporário: barrado pelo `O_NOFOLLOW|O_EXCL` do `gravar_json` (hooks/_comum.py:2579).
- Conteúdo: sem segredo nem dado pessoal; o `alvo` passa antes pela lista positiva `ALVO` (bin/forge-vigiar-ci:31, validado em :109), então quem ler o batimento recebe só número ou nome de branch restrito. O leitor (hook `vigia`, PR seguinte) ainda precisa validar forma, tamanho e prazo como o `ler_prs_abertos` faz; fica para o review dele.
- Janela entre `os.replace` e `chmod` (:70-71): o arquivo existe por instantes com o modo da umask, dentro da pasta de estado (`0700` no clone); conteúdo não sensível. Mesmo padrão já aceito em `gravar_prs_abertos`. Sem caminho de ataque.
- Import: `sys.path.insert` (:58) põe só a pasta do próprio script (resolvida) e o `forge_estado.vigia()` carrega de `hooks/` do mesmo plugin; nenhum caminho vem da entrada ou do repositório alvo.
- Rede: nada novo; o hook continua sem rede (ADR 0003), o batimento é que leva a informação a ele.

**A1** · evidência bin/forge-vigiar-ci:73 (sonda local com a pasta-pai sendo um arquivo regular: `NotADirectoryError` sobe de `gravar_batimento`; pasta-pai ausente: calado, como esperado) · caminho de ataque: nenhum (quem planta um arquivo na pasta de estado já é o próprio usuário) · severidade: baixa (robustez; o vigia cai em vez de seguir) · correção mínima: o `unlink` dentro de `try/except OSError: pass`, igual a bin/forge_estado.py:121-127 · esforço P · dono: autor da branch (desenvolvedor do PR 1132). Aberto por `não explorável:`, não bloqueia; fica a critério do tech-lead trazê-lo nesta rodada.

## Riscos aceitos e ferramentas
Sem risco aceito. Testes rodados localmente: `tests.test_vigiar_ci` (23, OK). Ferramentas de varredura de segredos, SAST e workflows ausentes do PATH desta estação (lacuna registrada; nada instalado, `R-CUSTO`); a mudança não toca workflow nem dependência.
