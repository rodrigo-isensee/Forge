---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-nucleo-texto
commit: 918027d2e6ac3fae28ed53921961ec2eb127f2a6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (PR 1074, E14.864)

1ª rodada, diff `e83f6403...918027d2` (9 arquivos, +111/-13): texto de `R-REVIEW`, `agents/jarvis.md`, `agents/tech-lead.md`, `agents/qa-engineer.md`, `skills/trabalho-em-paralelo/SKILL.md`, duas invariantes novas em `tests/config.json`, teste e mutantes. Decisão do dono: APROVADO-SEGUE-RECOMENDADO-SEPARADO (pedido v048, E14.833).

ci: `gh pr checks 1074` no head 918027d2: todos os jobs exigidos em `pass` (suíte 1/5 a 5/5, catraca, catraca (conferência), bateria (pareceres), bateria (verificações longas), instalação); só `bateria (espera parecer)` pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: controles do Forge (`docs/regras/R-REVIEW.md`, `tests/config.json`)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:
- Invariantes: `tests/config.json:509-510` só acrescenta duas frases; nenhuma invariante sai nem afrouxa. As que guardam o portão de segurança seguem na fonte: `docs/regras/R-REVIEW.md:14` ("o `recomendado` de segurança voltam ao autor") e `:16` ("a de segurança é corrigida antes"). O destino "ideias" (`:16`) vale para o cartão de review e QA; o recomendado de segurança continua voltando antes do merge (`R-SEGURANCA`).
- "Aprovado segue sozinho" (`agents/jarvis.md:33`, `agents/tech-lead.md:28`, `skills/trabalho-em-paralelo/SKILL.md:14`): o texto do Jarvis diz só "aprovado", sem "os portões", mas a junção não depende da leitura: o check exigido `bateria` fica pendente até os três pareceres (`tests/catraca.py:2185` TRES_PARECERES, job `pareceres` em `.github/workflows/ci.yml:608`, intocados neste diff). Sem caminho de junção com parecer de segurança faltando ou reprovado; nada a bloquear.
- Separação de papéis mantida (`R-REVIEW.md:15`, "a instância autora não revisa o próprio cartão").
- Teste novo `tests.test_achado_teto_doc.AprovadoSegueRecomendadoSeparado` rodado na cópia: 15 testes OK. Diff sem segredo, credencial, dependência nem workflow.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e `grep` por termos de segredo (vazio). Lacuna: varredor de segredos ausente no PATH da estação (não instalado, `R-CUSTO`); o diff é só texto e teste.
