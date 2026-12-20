---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-parecer-qa-autor-da-volta
commit: 4e8a89284de5cf3e3924558b44161374a65ec85f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049, cartão ENTREGA-PARECER-QA-DO-AUTOR-DA-VOLTA (PR 1578, revalidação E1.2667)

Revalidação só do delta (H3, `R-REVIEW`). Li a saída de `forge-check parecer delta docs/reviews/v049-entrega-parecer-qa-autor-da-volta.md`: intervalo `9db4a429..4e8a8928`, e no domínio estão `bin/forge-check`, o fragmento `changelog.d/`, `tests/test_forge_check_entrega.py` e as três specs de `tests/mutantes/` (`v049-entrega-parecer-qa-autor-da-volta.json`, `v049-entrega-volta-pareceres.json`, `v049-entrega-volta-pareceres-2.json`). Fora desse delta, nada foi relido.

## Parecer
**Aprovado.**

**Janela da troca de veredito (o ponto da volta, segurança A1).** `parecer_publicado_na_volta` agora chama `veredito_trocado` duas vezes. Com o parecer trazido, a primeira chamada (bin/forge-check:3763) varre a pasta inteira de P até o head, sem exclusão. Assim, a troca no próprio arquivo depois de P continua barrada. A segunda (bin/forge-check:3765) varre desde o Base-sha com `fora=nome`, e isso só exclui as versões do próprio arquivo. Um reprovado do mesmo `commit:` em outro arquivo da pasta, que o diff de P não mostra, segue contando desde o Base-sha, quer tenha saído antes de P, quer esteja presente em P. Sem P, `fora` é `None` e o comportamento é o de antes (tudo desde o Base-sha). A comparação `versao == fora` é exata, pelo caminho do `ls-tree`. Uma versão antiga do mesmo parecer com outro nome (renomeado) não é excluída e conta desde o Base-sha, o que é falha fechada. O git que falha segue contando como trocado.

**Recomendados da 1.ª rodada.** O primeiro (recalcular `parecer_trazido`) está resolvido: a variável `trazido` (bin/forge-check:3749) é calculada uma vez e reusada na guarda de autoria e nas duas chamadas. O segundo também: o título do PR 1578 agora traz `[afrouxa-regra: veredito trocado antes do parecer conferido]`.

**Testes (checklist 7, 11, 12).** Há 3 testes novos de comportamento, que rodam o `entrega` sem ler a fonte: o reprovado em outro arquivo presente em P, o reprovado em outro arquivo apagado antes de P e a troca no próprio arquivo depois de P com volta ao mesmo blob. Os três ficam fora do declarado. Rodei os 3 novos e os 2 do PR 1561 (caminho feliz e troca depois da conferida): `Ran 5 tests in 13.946s OK`.

**Mutantes.** Cada linha de guarda mudada tem mutante declarado:
- a guarda do próprio arquivo de P em diante (bin/forge-check:3763), nas duas direções: desligada e sempre recusando;
- a chamada desde o Base-sha (bin/forge-check:3765): `fora` anulado e o trazido dispensando a busca;
- a exclusão em `veredito_trocado` (bin/forge-check:3671): `fora` dispensando a pasta inteira.

O `de:` das guardas de autoria e de "nenhuma versão da pasta troca o veredito de X" foi realinhado nas duas specs anteriores. Não rodei o `bin/forge-mutante` aqui: o semáforo da máquina recusou (load1/nproc acima do teto 0,75, nada executado). Cito, então, o CI do head: as três `mutação (specs do diff)` estão verdes.

**Afrouxamento real: sim.** Em relação à `develop`, com o parecer trazido, um veredito trocado no próprio arquivo antes de P deixa de contar. A volta estreitou esse afrouxamento ao próprio arquivo: os outros arquivos da pasta voltam a contar desde o Base-sha. O destaque está no título. O rótulo é do dono (`R-CONFORMIDADE`).

**Regras e tamanho.** O delta tem cerca de 8 linhas de código e um comportamento só (H1). O fragmento do changelog acompanha a mudança. Não toca workflow, não traz dependência nova e não tem custo (`R-CUSTO`). O texto é neutro (`R-NEUTRO`).

**CI.** `gh pr checks 1578` no head 4e8a8928 (runs 50158380156 e 50158408806, `headSha` conferido) dá a suíte 10/10, a instalação, as mutações das três specs, o teto de pulados, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)` e `catraca (conferência)`, todos verdes. Ficam de fora só `bateria (espera parecer)`, `catraca (espera rótulo)` e `catraca`, que esperam o parecer e o rótulo.

- ci: 4e8a89284de5cf3e3924558b44161374a65ec85f verde
