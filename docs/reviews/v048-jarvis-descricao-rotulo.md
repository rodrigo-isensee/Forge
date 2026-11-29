---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-jarvis-descricao-rotulo
commit: 66e91580ec060b1c4b6362174dd2df51ed97fbd1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (E14.170, PR #972, revalidação da volta E14.137)

Revalidação por delta. Delta lido: `forge-check parecer delta docs/reviews/v048-jarvis-descricao-rotulo.md`, intervalo `b731d978..66e91580` sem o que veio da `develop`; no domínio: `bin/forge-testes`, `changelog.d/v048-jarvis-descricao-rotulo.md`, `docs/visao-geral.md`, `skills/briefs-e-conferencia/{autor-ate-o-merge.md,conferencia-da-entrega.md}`, `tests/config.json`, `tests/test_jarvis_rotulo_pelo_dono.py`. Do autor depois do merge (`git diff 2c97a7cc 66e91580`): 7 arquivos, +49 −6. O merge `2c97a7cc` da `develop` (c6edfe25) entrou sem conflito. A 1.ª rodada (head b731d978) está no histórico do git deste arquivo.

## Achados
- A1 (recomendado) tests/config.json:774 · A volta trocou o invariante "nas condições do `R-CONTRIB`" pelos dois novos; a frase "Vale também o resto das condições do `R-CONTRIB`" (conta dona, `R-LIMITES.md:54`) ficou sem trecho protegido. Fazer voltar um invariante para ela.

## Parecer
Aprovado.

- ci: 66e91580ec060b1c4b6362174dd2df51ed97fbd1 verde
- CI lido em `gh pr checks 972` no head 66e91580: suíte 5/5, instalação, catraca (conferência), bateria (passos, verificações longas, python 3.14), teto de pulados e árvore provada, todos `pass`.
- A1 da segurança: `conferencia-da-entrega.md:17` só deixa reaplicar o `afrouxa-regra` com decisão do dono registrada que cite o head novo (sha), depois de o dono ver o diff protegido desde o head rotulado (P9); sem ela, não renova e pergunta (`R-DECISAO`). O texto não trata mais o hook como barreira: diz que, com a mesma conta, o hook `conformidade` não distingue o Jarvis do dono. Os dois trechos novos estão em `tests/config.json:774-775`, e `tests/test_jarvis_rotulo_pelo_dono.py` confere as duas frases, a ausência da frase antiga do hook e o apontador na `SKILL.md`. Cumpre. O mérito de segurança fica com o parecer da segurança.
- `agents/jarvis.md` e `skills/briefs-e-conferencia/SKILL.md` são idênticos ao head aprovado b731d978 (`git diff b731d978 66e91580` vazio nesses dois arquivos): orçamento de palavras mantido.
- Meus recomendados: o A1 está em `docs/visao-geral.md:88` (descrição de PR e renovação de rótulo com decisão do dono no head; "não implementa código"); o A2, em `autor-ate-o-merge.md:7` (pendente aos 15 min: laço sem teto da regra 6 da `esperar-estado` até o estado terminal). Os dois cumprem.
- `bin/forge-testes:183`: uma linha, `test_jarvis_rotulo_pelo_dono` em `LEITORES_DE_TEXTO`. É necessária porque o módulo lê `skills/` (`MapaCobreOQueOsTestesLeem`). Não há guarda nova e não há mutante a declarar.
- Changelog: o fragmento ganhou a condição do head. Cumpre.
- Testes do diff, rodados à mão: `test_jarvis_rotulo_pelo_dono` (3 OK); `test_forge.RegrasInviolaveis` (3 OK); `test_testes_tocados.MapaCobreOQueOsTestesLeem`, `test_jarvis_nucleo` e `test_orcamento_instrucao` (59 OK).
- Commits: quatro da volta mais o merge, em Conventional Commits em português, com a etapa (E14.137).
