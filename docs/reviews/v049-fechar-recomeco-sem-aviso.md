---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-recomeco-sem-aviso
commit: 020d558b86748114f3062d19b153866dc1986fc0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049

E1.2863, primeira rodada, PR 1594 (I-090, recomeço do fechar sem aviso repetido): li o diff inteiro contra a develop (`573b5309..020d558b`): `bin/forge-fechar` (+16 -3), `tests/test_fechar_recomeco_aviso.py`, `tests/mutantes/v049-fechar-recomeco-sem-aviso.json` e o fragmento do `changelog.d/`.

## Achados
- A1 (recomendado) bin/forge-fechar:2567 · o filtro casa por trecho copiado do texto do aviso em bin/forge-check:2639 e nenhum teste lê o texto real; se ele mudar, o aviso volta a repetir sem que a suíte acuse. Cartão: teste em test_fechar_forge_check_real que confira o trecho na saída do forge-check real.
- A2 (recomendado) bin/forge-fechar:679 · com `erro_em_fundo` e sem `saida_em_fundo`, a redireção vai para "" e o filho falha; o único chamador passa os dois e o comentário diz "junto do saida_em_fundo". Cartão: usar `${saida_em_fundo:-/dev/stdout}` ou recusar a combinação.

## Sondas

## Parecer
Aprovado. Faz o que a E1.2858 pede, nem mais nem menos: sem tocar `bin/forge-check`, só no recomeço `--trazida` o stderr do `forge-check pr` do passo 1 vai a um arquivo e volta pelo `avisos_do_recomeco`, sem o aviso `suíte:` e com uma linha dizendo que o head é o novo; fora do recomeço o caminho antigo do `em_fundo` não muda. Violações (stdout) e o código do passo 1 seguem iguais; a cobrança do CI verde no head continua nos passos 4 e 6.

afrouxamento real: não. O aviso calado é o adiado de PARECER-SO-COM-CI-VERDE (bin/forge-check:2639, só com `adiar`); a violação correspondente e a exigência do CI verde no head nos passos 4 e 6 não mudam, e a linha nova ainda avisa que o CI deste head fica para eles.

Checklist: precedência de `[ "$trazida" = 0 ] || erro_p1="$(mktemp)" || die` correta (só falha do mktemp chega ao die); arquivo temporário apagado na mesma volta, como o `saida_p1`; tamanho 17 linhas de código, dentro do H1; commit único em Conventional Commits; fragmento no `changelog.d/` sem tocar `CHANGELOG.md`; R-NEUTRO sem termo de projeto. Guardas do diff com um mutante por linha (5, em tests/mutantes/v049-fechar-recomeco-sem-aviso.json), cada um preso a teste de comportamento do ramo de falha (subprocesso do `bash` com o ambiente do `AmbienteFechar`). A linha do `elif` em bin/forge-fechar:680 é a guarda antiga deslocada, coberta pelos testes de `test_fechar`.

Ferramentas citadas, sem refazer: `shellcheck bin/forge-fechar` rc=0 (rodado nesta cópia); `mutação (specs do diff) (tests/mutantes/v049-fechar-recomeco-sem-aviso.json)` pass no CI do head (run 50391715800); `bin/forge-testes --listar` inclui `test_fechar_recomeco_aviso` no dirigido.

- ci: 020d558b86748114f3062d19b153866dc1986fc0 verde
`gh pr checks 1594` no head: todos concluídos e verdes (suíte 1/10 a 10/10, instalação, mutação, catraca (conferência), bateria (passos), bateria (verificações longas)), fora `bateria (espera parecer)` pendente pelo parecer.
- suíte: 020d558b86748114f3062d19b153866dc1986fc0 rc=0 módulos=test_fechar_recomeco_aviso (Ran 3 tests, OK)
