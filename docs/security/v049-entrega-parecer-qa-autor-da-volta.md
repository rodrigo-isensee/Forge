---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-parecer-qa-autor-da-volta
commit: 9db4a429f9792d2f856fb07f45389ece2ce98513
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049 (E1.2661, PR 1578, parecer de QA do autor da volta)

Escopo: diff `86a14f29..9db4a429` (5 arquivos): `bin/forge-check:3759` (a janela do `veredito_trocado` no `parecer_publicado_na_volta`), 7 testes em `tests/test_forge_check_entrega.py:523-576`, a spec de mutantes nova, o EV13 realinhado e o fragmento do changelog.

Afrouxamento real: sim. Com o parecer trazido (o `parecer conferido` P do blob do head), a troca de veredito antes de P deixa de contar; antes, contava desde o Base-sha. O afrouxamento é limitado e intencional: sem P, a janela continua a começar no Base-sha (`parecer_trazido` devolve None e o `or base_sha` entra), e a árvore do próprio P segue lida (`versoes = [de] + shas`). Por isso o rótulo `afrouxa-regra` que a catraca pede tem motivo real, e não só por tocar o `bin/forge-check`.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check entrega`, a guarda da troca de veredito do parecer de portão)

## Achados
- A1 (recomendado) bin/forge-check:3759 · Com P, o reprovado do mesmo `commit:` em outro arquivo da pasta, apagado antes de P, deixa de contar (sonda: rc 0; antes, fora). O diff de P só mostra o aprovado: o comentário em :3757 ("já foi lido na conferência de P") não vale ali. Dispensar antes de P só as versões de `nome`.

## Sondas

## Detalhe dos achados
Conferido o pedido do brief:
- Com o parecer trazido, a janela começa em P (`bin/forge-check:3759`); sem ele, no Base-sha. `parecer_trazido` (`bin/forge-check:3001`) exige o blob do head igual ao de P e P ancestral do head. Os testes do conferido do reprovado, sem registro, registro de outro papel e texto mudado depois da publicação ficam fora, como devem.
- A troca depois de P segue contando (`test_pr_1561_troca_depois_da_conferida_segue_fora`), e o reprovado de outro arquivo ainda presente na árvore de P também conta. Isso foi provado por uma sonda própria no scratchpad (rc 1, x.md e y.md fora).
- Os 8 testes (os 7 novos e o do EV13) passam localmente. Os mutantes da spec `tests/mutantes/v049-entrega-parecer-qa-autor-da-volta.json` e o EV13 de `tests/mutantes/v049-entrega-volta-pareceres-2.json` morrem em `bin/forge-check:3759`. A suíte inteira está verde no CI do head (run 50146950219); faltam só o parecer e o rótulo.

A1. Evidência: `bin/forge-check:3759`, com o comentário em `:3757`. A sonda, fora da árvore e sobre a classe `VoltaComPortaoRetomado`, segue estes passos: o autor qa-engineer grava `docs/qa/y.md` reprovado com `commit:` X2, depois o apaga, depois grava `docs/qa/x.md` aprovado de X2, publicado, com `parecer conferido` do commit do aprovado. Esperado: fora, como no Base-sha. Obtido: rc 0, `escopo: ok (anexo do portão ...) docs/qa/x.md`.

Caminho de ataque: uma instância qa-engineer autora da volta tira o reprovado de X2 de outra instância QA e grava o aprovado num arquivo novo. O Jarvis confere P vendo, no diff de P, só um aprovado novo, e não a troca. Atenuantes: o `reprovados_escondidos` aceita por desenho (AQ-5) a troca do mesmo papel sobre o mesmo commit, e o ator é um agente da fábrica com o papel QA. Severidade: baixa.

Correção mínima: com P, dispensar antes de P só as versões do próprio `nome`, e contar desde o Base-sha as de outro arquivo da pasta. Acrescentar o caso da sonda como teste negativo. A alternativa é corrigir o comentário e a docstring, registrar o caso como aceito e levar a escolha ao dono. Esforço: P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Não há risco aceito. Usei leitura estática, git, gh (só leitura), o executor de testes local e `forge-mutante`. Não rodei a varredura de segredos: o diff não tem credencial e as fixtures são sintéticas.
