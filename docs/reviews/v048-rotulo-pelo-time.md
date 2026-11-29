---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-pelo-time
commit: e2d90cc688db5e78cd39ce9a49ff7899fda1c73a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (melhoria/v048-rotulo-pelo-time, #1000, E14.272)

1.ª rodada completa no head e2d90cc6 (base 03eeb589), item E14.236 (decisão do dono de 29/11, opção A). Diff: 5 arquivos, +60 −9, um commit `feat(regras)` com mensagem clara; título do PR com o destaque `[afrouxa-regra: decisão do dono 29/11 opção A]`.

## O que foi lido
- `docs/regras/R-LIMITES.md:54-55`: o item do rótulo passa a valer só na `main`; a proibição vem antes da exceção da `develop` e da `homolog` (o teste confere a ordem) e o PR da `main` lista toda regra afrouxada. O checklist de merge troca "rótulo do dono" por "rótulo". Na parte da `main`, faz o que o dono decidiu.
- `docs/regras/R-LIMITES.md:8,11,17,30`: os quatro cortes são proveniência `(AV5, 2026-11-10)`, a frase "a de cada trecho vem nele" e dois parênteses de custo nas medidas de R-MAIN e R-VERIFY. Nenhum é regra nem invariante; nenhum teste os procura.
- `skills/briefs-e-conferencia/conferencia-da-entrega.md:17`: a renovação separa a `main` (decisão do dono que cita o head, texto mantido) da `develop`/`homolog` (`forge-check pr` aprovado no head, registrado no Histórico antes de aplicar).
- `tests/config.json`: a invariante antiga sai e entra a da `main`, mais quatro trechos; a parte da `main` fica protegida. Afrouxamento declarado no título, com a decisão citada.
- `tests/test_jarvis_rotulo_pelo_dono.py`: 5 testes novos de texto, coerentes com o item (o diff não tem guarda de código, então não há mutante a declarar).
- Contra a decisão: o dono pediu "o time aplique e renove [...] com a ferramenta conferindo isso". O diff só muda texto; nada na ferramenta confere base, head ou pareceres antes do rótulo. O próprio autor registrou isso no Histórico (cartão ROTULO-PELO-TIME-FERRAMENTA). Do jeito que está, a exceção vale já, sem a conferência que a decisão põe como condição: é mais do que o dono decidiu.
- A ADR 0018, Emenda ROTULO-PELO-TIME (linha 203), diz que o time só põe o rótulo depois do merge da R3 (a catraca confere a lista da `main`). O texto novo dá o efeito antes e não toca a ADR.
- Cito, sem refazer, o parecer de segurança do mesmo head, commitado em 0f09bcfa (`docs/security/v048-rotulo-pelo-time.md`, reprovado): A1 (herança S-16 do rótulo na catraca da `main`) e A2 (o hook só confere a conta, sonda S1).

## Verificações
- Testes do diff, à mão no head: `python3 -I tests/test_jarvis_rotulo_pelo_dono.py` · Ran 8 tests, OK.
- `bin/forge-testes --listar --base 03eeb589…` · suíte completa (o `tests/config.json` muda), que fica no CI.
- `bin/forge-mutante --cobertura --base 03eeb589aafc01a173d50dbbdc9c23ba629edcd7` · `rev=e2d90cc6…`, sem guarda descoberta.
- CI do head: o run 46246138322 do e2d90cc6 estava com suíte 1-5, bateria 3.14 e verificações longas pendentes quando o parecer de segurança (0f09bcfa) entrou; o run do descendente estava na fila. Catraca (conferência), bateria (passos), instalação e árvore já provada verdes. O parecer é reprovado pelo requisito, não pelo CI.

## Achados
- A1 (bloqueante) docs/regras/R-LIMITES.md:54 · Requisito: a decisão de 29/11 pede o rótulo do time "com a ferramenta conferindo isso"; o diff só muda texto e a exceção vale já. Escreva que a exceção da develop e da homolog só vale depois do merge do cartão ROTULO-PELO-TIME-FERRAMENTA, ou traga a conferência no hook.
- A2 (recomendado) docs/adr/0018-autorizacao-do-dono-gravada.md:203 · A Emenda ROTULO-PELO-TIME adia o efeito do time até a R3; o texto novo não a cita nem a emenda. Alinhe a ADR à decisão de 29/11 no mesmo cartão da A1.
- A3 (recomendado) hooks/conformidade.py:3665 · Comentário (3491) e mensagem de recusa seguem dizendo que só o dono aplica o rótulo, em qualquer base; ficam velhos com a regra nova. Acerte no cartão da ferramenta.

## Parecer
Reprovado. A parte da `main` e os cortes de R-LIMITES estão corretos e protegidos; o que falta é a condição que o dono pôs: a ferramenta conferir as três revisões no head antes de o time rotular. A1: arquivo `docs/regras/R-LIMITES.md:54` (e a linha da skill) · a exceção vale sem conferência · sugestão: a linha de vigência presa ao merge do cartão ROTULO-PELO-TIME-FERRAMENTA, como a alternativa da segurança (A2 dela) · bloqueia. A2 e A3 são recomendados e cabem no mesmo cartão.
