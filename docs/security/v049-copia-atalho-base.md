---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: b9962b0667a2488624ebb27eca0d0ae1282cf512
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-copia-atalho-base (PR 1556, E1.2514, revalidação)

## Gatilhos
Gatilhos: execução fora do sandbox, git sobre pasta que o agente escreve, ferramenta escolhida por caminho, origin privado sem credencial (O3)

## Achados
- A2 (recomendado) bin/forge-copia:1113 · não explorável: a recusa da base_conferida (impressa em :1245-1246) mostra a URL com userinfo, mas o mesmo clone grava essa URL no .git/config da cópia, que o agente já lê; nada novo exposto. Vem da develop (0d85f25f), fora do delta: cartão, passar por sem_credencial.

## Sondas

## Detalhe dos achados
Delta lido (`forge-check parecer delta`, 357ddab3..b9962b06, no domínio só `bin/forge-copia` e `scripts/jarvis`).

**A1 da rodada anterior: corrigido.** `bin/forge-copia:605-607` (`sem_credencial`) troca o userinfo por `***` e `:1080` passa a recusa por ela; `scripts/jarvis:82` cria a pasta e o registro com `umask 077` num subshell, sem mudar a umask do resto do atalho. Teste `tests/test_jarvis_base_abertura.py::test_credencial_do_origin_fora_da_tela_e_do_registro` (tela e registro sem o segredo, registro sem bit de grupo e outros); rodei o arquivo na cópia: 18 testes OK. Mutação local numa cópia descartável: tirar o `sem_credencial` de `:1080` ou o `umask 077` de `scripts/jarvis:82` reprova esse teste (o primeiro é o mutante de `tests/mutantes/v049-copia-leve-c4-2.json`, verde no CI). A regex cobre usuário e token, `%40` codificado e `ssh://`; o `@` cru na senha deixa um resto, mas essa URL o git e o curl já recusam (sonda local: `Bad hostname`), então não há credencial válida exposta. O aviso novo de `scripts/jarvis:88` só cita o caminho do registro.

**A2 (nova, baixa, não explorável, cartão; dono `tech-lead`, esforço P).** Evidência: `bin/forge-copia:1112-1113` formata `url!r` sem `sem_credencial` e `:1245-1246` imprime no stderr do agente quando `forge-copia clone --origem <pasta local>` lê um origin com token na URL (`origem_real`, `:256-266`). Caminho: o texto vai à transcrição da sessão; mas o `git clone` seguinte grava a mesma URL no `.git/config` do clone, legível pelo mesmo agente no sandbox, então ninguém novo ganha a credencial. Não bloqueia este merge: a linha já está na develop (commit 0d85f25f), fora do delta. Correção mínima: `sem_credencial(url)` em `:1113`, com um caso no teste do clone.

CI: run 49749777458 no head b9962b0667a2488624ebb27eca0d0ae1282cf512, `completed success`, 25 checks verdes, pendentes só `bateria (espera parecer)` e `pareceres` (esperam os pareceres), lido em 2026-12-16T08:57Z.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: o varredor de segredos, o SAST e o auditor de dependências seguem ausentes no PATH (lacuna); o delta não tem dependência nem segredo versionado, conferido à mão.
