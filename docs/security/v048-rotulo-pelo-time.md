---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-pelo-time
commit: 781c01b055a841dd97b864b4079ac3d5cac4d8ef
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1000, ROTULO-PELO-TIME, volta 1)

Delta lido (`forge-check parecer delta`): `e2d90cc6..781c01b0`. No domínio: `docs/regras/R-LIMITES.md`, `skills/briefs-e-conferencia/conferencia-da-entrega.md`, `docs/adr/0018-autorizacao-do-dono-gravada.md`, `tests/config.json`. Fora do domínio: o fragmento do changelog e `tests/test_jarvis_rotulo_pelo_dono.py`, lido para conferir as invariantes. A decisão do dono de 29/11 (opção A) não está em revisão.

Gatilhos: regra protegida afrouxada (R-LIMITES, `R-CONTRIB`), exceção da catraca (rótulo `afrouxa-regra`), invariantes de `tests/config.json`.

Resultado: a exceção do time agora espera o merge do cartão ROTULO-PELO-TIME-FERRAMENTA nos três lugares: R-LIMITES.md:54, conferencia-da-entrega.md:17-18 e a atualização de 29/11 na Emenda ROTULO-PELO-TIME do ADR 0018. Até esse merge, o rótulo fica com o dono em toda base, como era antes do PR. A condição vem antes da regra do time, e o teste confere essa ordem. Seis invariantes novas protegem a condição. Nenhum trecho do texto deixa o time pôr o rótulo antes de a ferramenta existir. Os dois cortes de proveniência (diretriz 36 e o parêntese de `verificada_por`) não mudam a regra.

## Achados anteriores (rodada e2d90cc6)
- A1 (catraca da `main` herda o rótulo do time): sem efeito no texto enquanto o time não puder rotular. A correção de ferramenta vai para o cartão ROTULO-PELO-TIME-FERRAMENTA, citado em conferencia-da-entrega.md:18 e no ADR 0018 ("a catraca do PR da `main` não herda o rótulo do time"). Fechado neste PR.
- A2 (o hook não confere base, head nem pareceres): o autor seguiu a alternativa que eu propus (a exceção só vale depois do cartão). O hook e a sonda S1 vão para o cartão. Fechado neste PR.
- A3 (os três tipos de parecer): corrigido em conferencia-da-entrega.md:18 (`review`, `qa`, `revisao-seguranca` com `commit:` igual ao head, mesmo em classe sem segurança). O teste `test_os_tres_tipos_citados_sao_os_exigidos_da_ferramenta` amarra o texto a `EXIGIDOS`.
- A4 (primeira aplicação): corrigido ("na primeira aplicação e em cada renovação", com o registro no Histórico antes de aplicar).
- A5 (R3 e a contradição no ADR 0018): corrigido. A atualização de 29/11 da emenda põe R3 no cartão e deixa o efeito de R1 esperando por ele.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fica um risco residual, já registrado no texto e não novo: com a conta do `gh` igual à do dono, o hook não distingue o agente do dono (conferencia-da-entrega.md:17), e a barreira até o cartão é a decisão que cita o head. Ferramentas: leitura do diff e `python3 -m unittest tests.test_jarvis_rotulo_pelo_dono` (11 testes, OK). CI do head 781c01b0 (PR 1000): todos os checks verdes, incluindo suíte 1-5, bateria, catraca e instalação. Não rodei varredura de segredos nem de dependências, porque o delta é só texto e teste.
