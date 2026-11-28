---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-jarvis-descricao-rotulo
commit: b731d9784f5dc10fea81dfbdaf31f3a5d89f8534
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (E13.51, textos do Jarvis, decisões A e B do dono de 28/11 11:47)

1.ª rodada completa no head b731d978 (base a1971853). Diff lido inteiro: `agents/jarvis.md`, `skills/briefs-e-conferencia/{SKILL.md,autor-ate-o-merge.md,conferencia-da-entrega.md}`, `tests/config.json`, fragmento do changelog. Conferidos contra `hooks/conformidade.py`, `hooks/conformidade.json`, `tests/catraca.py`, `.github/workflows/catraca.yml` e `docs/regras/R-LIMITES.md`.

## Gatilhos
Gatilhos: texto de agente que muda limite de papel (R-LIMITES, R-CONFORMIDADE), rótulo de exceção da catraca (R-CONTRIB)

## Achados
- A1 (bloqueante) skills/briefs-e-conferencia/conferencia-da-entrega.md:17 · A renovação automática do afrouxa-regra depois de um envio anula o P9: o rótulo só cai quando o conteúdo protegido mudou desde que o dono o viu, e o Jarvis, na conta do dono, o reaplica sem o dono ver o delta. Exigir decisão do dono que cite o head novo.

## Sondas
- S1 · gh api user --jq .login (conta do gh da sessão) contra a chave dono de tests/config.json · espera: contas diferentes, para o exigir_dono do hook barrar o Jarvis · obtido: as duas iguais (a conta da sessão é a do dono), o hook deixa passar

## Detalhe dos achados
**A1.** Evidência: `skills/briefs-e-conferencia/conferencia-da-entrega.md:17` e `agents/jarvis.md:23` ("renovação de rótulo" em "Faço eu"). O único rótulo que a catraca pede é `afrouxa-regra` (`tests/catraca.py`, `ROTULO`). Pelo P9/PARECER-CONTEUDO (decisão do dono de 08/11; `tests/catraca.py:7-9`, `VIGIADOS_DO_ROTULO`) e por `docs/regras/R-LIMITES.md:54`, o rótulo fica preso ao conteúdo protegido que o dono viu: push sem arquivo protegido não o derruba. Logo, todo caso de "renovação" é exatamente um envio que mudou arquivo protegido (hook, workflow, catraca, `tests/config.json`) depois do rótulo. A catraca só confere que o último `labeled` é do login dono e posterior ao push (`tests/catraca.py:1352-1366`); o hook só confere que a conta do `gh` é a dona (`hooks/conformidade.py:3654-3663`). Na estação do Forge as duas são a mesma conta (S1), então nenhuma das duas distingue o dono do Jarvis.
Caminho de ataque: um autor (agente com brief ou instrução injetada num arquivo lido) envia, depois do rótulo, um segundo afrouxamento num arquivo protegido; a catraca derruba o rótulo; pelo texto novo, o Jarvis o reaplica "direto"; a catraca passa e o `tech-lead` mescla na `develop`. O controle de exceção do dono vira automático para conteúdo que ele não viu. A cláusula "decisão do dono registrada" do texto não é conferida por ferramenta e, lida com a decisão B ("renovação do rótulo são suas"), autoriza o reaplicar sem olhar o delta.
Severidade: alta (contorno de controle protegido; pré-condição realista e presente agora).
Correção mínima (texto, sem código): em `conferencia-da-entrega.md:17`, a renovação do `afrouxa-regra` só com decisão do dono registrada que cite o head novo (sha) depois de ele ver o diff dos arquivos protegidos desde o head rotulado; sem ela, o Jarvis pede o rótulo ao dono como hoje. Trocar "o hook `conformidade` confere a conta" por texto que não o apresente como barreira (na conta do dono, ele não barra). Invariante novo no `tests/config.json` para a condição. Esforço: P. Dono: autor do E13.1 (instância do `tech-lead` que escreveu a branch).
Se o dono quiser a renovação sem ver o delta (leitura literal da decisão B), é risco aceito: pergunta ao dono pelo Jarvis (`R-DECISAO`) e aceite em `docs/security/aceites/`, com este parecer passando a `riscos-aceitos`.

## Conferido sem achado
- Abrir e mesclar PR seguem com o `tech-lead`: `hooks/conformidade.json` `acoes.pr_criar` e `pr_merge_integracao` = `tech-lead`, sem mudança neste PR; o texto novo repete isso (`conferencia-da-entrega.md:16`) e `R-LIMITES.md:55` segue igual.
- O Jarvis não ganha escrita nova pelos hooks: nenhum hook, `conformidade.json` ou workflow muda neste diff. A falta de restrição de escrita de código ao papel `jarvis` é anterior (a regra "não implementa" sempre foi só textual) e não piora aqui; o invariante "Você não implementa código." passa a protegê-la.
- Descrição do PR por `gh pr edit --body-file`: o corpo chega à catraca só por `env:` (`.github/workflows/catraca.yml`, modo `pr-texto`), sem interpolação em `run:`; desmarcar o item do rótulo no corpo não dispensa a catraca, que decide pelo diff.
- Checks em 15 min (decisão A): só leitura (`gh pr checks`), sem nova permissão.
- A frase "A pessoa valida e faz o merge na `main`" saiu de `agents/jarvis.md`, mas segue em `skills/fluxo-do-pedido/SKILL.md:12`, que o Jarvis lê antes de responder; o R-MAIN continua no pre-push e no CI.
- Título do PR #972 traz `[afrouxa-regra: ...]`, como a decisão B e o `CLAUDE.md` pedem.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: no CI do PR #972; no momento do parecer, `catraca`, `bateria (pareceres)`, `bateria (passos)` e `instalação` em pass e as partes da suíte pendentes; este parecer não afirma CI verde. Ferramentas: o varredor de segredos não está no PATH (lacuna; o diff é só texto e foi lido inteiro, sem segredo visto); nada instalado.
