---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-jarvis-descricao-rotulo
commit: 66e91580ec060b1c4b6362174dd2df51ed97fbd1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (revalidação da volta E14.137 do #972, E14.172)

Volta por delta: parecer anterior no head b731d978 (reprovado, A1 alto). Delta lido por `forge-check parecer delta` (b731d978..66e91580, sem o que veio da develop) e pelos quatro commits da volta sobre o merge 2c97a7cc: `skills/briefs-e-conferencia/conferencia-da-entrega.md`, `skills/briefs-e-conferencia/autor-ate-o-merge.md`, `tests/config.json`, `bin/forge-testes` (uma linha em `LEITORES_DE_TEXTO`), `tests/test_jarvis_rotulo_pelo_dono.py`, `docs/visao-geral.md`, fragmento do changelog. `agents/jarvis.md` não muda entre o merge e o head (voltou ao texto aprovado). O merge da develop (c6edfe25) não toca nenhum arquivo desta branch.

## Gatilhos
Gatilhos: texto de agente que muda limite de papel (R-LIMITES, R-CONFORMIDADE), rótulo de exceção da catraca (R-CONTRIB)

## Detalhe dos achados
**A1 (bloqueante, alta) da rodada anterior: resolvido.** `conferencia-da-entrega.md:17` agora só deixa o Jarvis reaplicar o rótulo com decisão do dono registrada que cite o head novo (sha), dada depois de ver o diff dos protegidos desde o head rotulado; sem ela, não renova e pergunta (`R-DECISAO`). O hook deixou de ser apresentado como barreira: o texto diz que, na conta do dono, ele não distingue o Jarvis (a sonda S1 da rodada anterior segue valendo e está citada no teste). Nenhum outro caminho de renovação é sugerido: `agents/jarvis.md:23` só aloca a tarefa ao Jarvis e o núcleo manda ler `skills/briefs-e-conferencia/SKILL.md` (`agents/jarvis.md:29`), que aponta a condição (`SKILL.md:19`); `docs/visao-geral.md:88` repete "com decisão do dono no head". Provas: invariantes novos em `tests/config.json:774-775`; `tests/test_jarvis_rotulo_pelo_dono.py` (3 testes, rodados aqui: OK) barra a volta do texto antigo e a perda do apontador da skill.
O invariante "nas condições do `R-CONTRIB`" saiu, mas nasceu neste mesmo PR (não existe na develop) e foi trocado por dois mais estritos: não é afrouxamento frente à base.

Conferido sem achado no delta:
- `autor-ate-o-merge.md:7`: o laço sem teto da regra 6 de `esperar-estado` é só leitura de `gh pr checks`; sem permissão nova.
- `bin/forge-testes`: só inclui o módulo novo na tupla de leitores de texto; não muda o plano de testes de controle nem a catraca.

Cartão (fora do delta, anterior a este PR): `docs/regras/R-LIMITES.md:54` diz só "decisão do dono registrada" para o `afrouxa-regra`, sem prendê-la ao head; uma decisão antiga pode ser lida como permanente por quem não lê a skill. Proposta: a regra exigir que a decisão cite o head rotulado (como P9 e a skill já fazem). Severidade baixa (a skill, que é a instrução operacional do Jarvis, já fecha o caminho). Dono: o mantenedor das regras (`tech-lead`), por PR próprio.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do Revisar-sha 66e91580 no PR #972: todos os checks exigidos em pass (suíte 1/5 a 5/5, baterias, instalação, catraca e conferência); os pulados são os de push na develop. Ferramentas: o varredor de segredos não está no PATH (lacuna; o delta é texto e uma linha de tupla, lido inteiro, sem segredo visto); nada instalado.
