---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-pelo-time
commit: 781c01b055a841dd97b864b4079ac3d5cac4d8ef
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (melhoria/v048-rotulo-pelo-time, #1000, E14.298)

Revalidação da volta 1 no head 781c01b0, só o delta. Rodada anterior: reprovado no head e2d90cc6 (E14.272), com A1 bloqueante e A2, A3 recomendados.

## Delta lido
`forge-check parecer delta docs/reviews/v048-rotulo-pelo-time.md` · intervalo e2d90cc6..781c01b0, um commit `fix(regras)` com mensagem clara, 6 arquivos no domínio: `changelog.d/v048-rotulo-pelo-time.md`, `docs/adr/0018-autorizacao-do-dono-gravada.md`, `docs/regras/R-LIMITES.md`, `skills/briefs-e-conferencia/conferencia-da-entrega.md`, `tests/config.json`, `tests/test_jarvis_rotulo_pelo_dono.py`.

- A1 (antes bloqueante), resolvido: `docs/regras/R-LIMITES.md:54` prende a exceção da `develop` e da `homolog` ao merge do cartão ROTULO-PELO-TIME-FERRAMENTA. Em `conferencia-da-entrega.md:17-18`, a renovação antes do cartão fica com o dono em toda base, e o item do time põe a condição antes da regra (o teste confere a ordem). Cobre a primeira aplicação e a renovação, com os três pareceres no head mesmo sem segurança na classe. Faz o que a decisão de 29/11 pede, sem dar efeito antes da conferência pela ferramenta.
- A2 (antes recomendado), resolvido: a Emenda ROTULO-PELO-TIME do ADR 0018 ganha a "Atualização de 29/11": R1 espera o cartão, que traz R3 e a conferência. Fica coerente com o "Estado da emenda" (R1 só depois de R3).
- A3 (antes recomendado), sai: com a exceção sem efeito até o cartão, o comentário e a recusa do hook (`hooks/conformidade.py:3491,3665`, "só o dono") seguem certos hoje; o acerto é do próprio cartão da ferramenta.
- Proveniências tiradas (`verificada_por` de R-LIMITES e "(diretriz 36 do dono, 2026-11-17)" no item do projeto): não eram regra nem invariante. Os testes e mutantes que citam a diretriz 36 (`tests/test_hooks.py`, `tests/mutantes/v0475-dir36.json`) citam o hook, não esse texto.
- Frase partida em R-LIMITES:54: o sentido não muda ("Fora disso, ... proibido" segue ligado à `main`); as invariantes antigas da linha seguem casando.
- `tests/config.json`: uma invariante nova em R-LIMITES e, na skill, as duas da renovação pelo time trocadas por sete que protegem a condição do cartão. Nada da parte da `main` sai.
- Testes: 6 novos ou reescritos, de texto. O que confere os `EXIGIDOS` de `bin/forge_autorizacao.py` evita que o texto e a ferramenta divirjam. O delta não tem guarda de código, então não há mutante a declarar.

## Verificações
- `python3 -I tests/test_jarvis_rotulo_pelo_dono.py` no head · Ran 11 tests, OK.
- `bin/forge-mutante --cobertura --base e2d90cc688db5e78cd39ce9a49ff7899fda1c73a` · `rev=781c01b0…`, sem guarda descoberta.
- CI lido em `gh pr checks 1000`: run 46249405772, headSha 781c01b0 conferido; suíte 1-5, bateria, instalação, catraca e teto de pulados verdes.
- ci: 781c01b055a841dd97b864b4079ac3d5cac4d8ef verde

## Parecer
Aprovado. Este parecer não se opõe à decisão de afrouxar, que é do dono. O delta põe a condição que o dono pediu (a conferência pela ferramenta) antes do efeito, alinha o ADR 0018 e protege o texto com invariantes e testes.
