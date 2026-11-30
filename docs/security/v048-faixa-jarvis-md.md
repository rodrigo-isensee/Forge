---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-jarvis-md
commit: 77573c1ce03a0a2916f9330c41fab280e3096f45
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.366, PR 1010, volta 1, delta)

Delta lido: `forge-check parecer delta docs/security/v048-faixa-jarvis-md.md`, intervalo `9bd5888f..77573c1c`, `revalida: sim`. No domínio: `agents/jarvis.md` (passo 6, linha 31). Fora do domínio, lidos por inteiro por serem a trava e a citação da regra: `tests/test_jarvis_nucleo.py:168` e `docs/melhoria/faixa-jarvis-md.md:9,12`. A rodada anterior está no git (`3e898164`).

- ci: 77573c1ce03a0a2916f9330c41fab280e3096f45 verde

Gatilhos: controles do Forge (a regra de volta do recomendado de segurança no núcleo do Jarvis).

## Estado dos achados anteriores
- A1 (bloqueante, rodada 1): resolvido. `agents/jarvis.md:31` agora diz "o não explorável pelo revisor sem outra volta vira cartão": quem julga a explorabilidade é o revisor de segurança, não o Jarvis, como pedem a decisão C do dono e `R-SEGURANCA` (o parecer só vale do papel de segurança). Não afrouxa o recomendado explorável: ele continua voltando ao autor. Travado pelo `assertIn` com a mesma frase em `tests/test_jarvis_nucleo.py:168`. O núcleo segue dentro do teto (`test_o_nucleo_segue_no_teto` e o teto do núcleo passam).

## Conferido no delta, sem achado
- `docs/melhoria/faixa-jarvis-md.md:12` cita `R-SEGURANCA` pelo ID e pela linha (`docs/regras/R-SEGURANCA.md:17`), sem copiar o texto; `test_forge.AntiDuplicacao` passa.
- O A2 do review está anotado como cartão SEGURANCA-RECOMENDADO-ALINHAR-FONTES na mesma linha. As fontes que ficam com a regra antiga são mais restritivas que o passo 6, então a divergência até o cartão não abre caminho de ataque.
- Rodei `python3 -m unittest tests.test_jarvis_nucleo tests.test_forge.AntiDuplicacao` no head: 48 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática; o delta não traz código executável, segredo nem dependência.
