---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-parecer-qa-autor-da-volta
commit: 4e8a89284de5cf3e3924558b44161374a65ec85f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049-entrega-parecer-qa-autor-da-volta (E1.2668, PR 1578, revalidação da volta 1)

- ci: 4e8a89284de5cf3e3924558b44161374a65ec85f verde

`gh pr checks 1578` no head: suíte 1/10 a 10/10, instalação, teto de pulados, mutação das três specs do diff e as demais baterias concluídas e verdes. Fora do critério ficam `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes, e o `catraca` do 1.º run, vermelho; os três esperam este parecer e o rótulo do dono, e o `catraca (conferência)` do mesmo run passou.

afrouxamento real: sim. O guarda `veredito_trocado` de `parecer_publicado_na_volta` continua mais frouxo que na base: com o parecer trazido, as versões do próprio arquivo antes do `parecer conferido` P deixam de contar. A volta o estreitou: o resto da pasta (outro arquivo, como um reprovado em `y.md`) segue contando desde o Base-sha (`fora=nome`), e o título do PR agora traz o destaque `afrouxa-regra`.

## Delta da volta 1 (`forge-check parecer delta`, 9db4a429..4e8a8928, domínio código e testes)
`bin/forge-check` (`veredito_trocado(..., fora=None)`, `trazido` lido uma vez, duas chamadas: do P em diante sem `fora`, desde o Base-sha com `fora=nome`), `changelog.d`, três specs de mutantes e `tests/test_forge_check_entrega.py`. Conferido contra o achado A1 do parecer anterior (recomendado): o caso "reprovado em outro arquivo ainda presente em P" agora tem teste e mutante.

## Critério → teste → resultado (só o que a volta tocou; os 7 da rodada anterior seguem verdes)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Reprovado em outro arquivo, apagado antes de P, segue contando (segurança A1) | `test_pr_1578_reprovado_em_outro_arquivo_apagado_antes_de_p_segue_fora` | troca fora do próprio arquivo, antes de P | passou; prova (cai na base 9db4a429) |
| Reprovado em outro arquivo ainda presente em P segue contando (meu A1) | `test_pr_1578_reprovado_em_outro_arquivo_presente_em_p_segue_fora` | árvore de P | passou; guarda, mata o mutante M3 |
| Troca no próprio arquivo depois de P conta | `test_pr_1578_troca_no_proprio_arquivo_depois_de_p_segue_fora` | troca depois de P | passou; guarda, mata o mutante M1 |
| Trazido sem troca antes de P aprova | `test_pr_1561_autor_qa_reprova_e_aprova_o_mesmo_commit_conferido` | troca no próprio arquivo antes de P | passou; mata M2 e M5 |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_check_entrega`: 62 testes, OK.
- Vermelho (`bin/forge-testes --vermelho 9db4a429f9792d2f856fb07f45389ece2ce98513 --modulos tests.test_forge_check_entrega`, rc=0): `vermelho: base=9db4a429f979 head=4e8a89284de5 módulos=test_forge_check_entrega (restrito por --modulos)`; `contagem: não prova (passa na base)=61; prova (asserção)=1`. Prova: `test_pr_1578_reprovado_em_outro_arquivo_apagado_antes_de_p_segue_fora` (H=ok, B=falha). Os outros dois testes novos passam na base por serem guardas da recusa que a correção não pode afrouxar; a prova deles é o mutante (M1 e M3), abaixo.
- Mutação (`bin/forge-mutante tests/mutantes/v049-entrega-parecer-qa-autor-da-volta.json --base 9db4a429f9792d2f856fb07f45389ece2ce98513`, `base=9db4a429f9792d2f856fb07f45389ece2ce98513 mb=9db4a429f9792d2f856fb07f45389ece2ce98513 rev=4e8a89284de5cf3e3924558b44161374a65ec85f`): M1 morreu (bin/forge-check:3763), M5 morreu (3763), M2 morreu (3765), M3 morreu (3765), M4 morreu (3671); nenhum sobrevivente. As specs `v049-entrega-volta-pareceres.json` e `-2.json` só tiveram o `de` alinhado ao `trazido`; passaram no CI do head (`mutação (specs do diff)`).
- Cobertura (`bin/forge-mutante --cobertura --base 86a14f290ec32b351b430580d22555d4e192a4bf`): as linhas de guarda mudadas 3671, 3750, 3763 e 3765 têm mutante declarado (M4; EV9, EV10, EV8; M1 e M5; M2, M3, EV13); sem linha de guarda descoberta.
- Janela de carga: não há E2E nem medição de velocidade; a 1.ª tentativa do `forge-mutante` recusou por carga do nó (load1/nproc acima do teto 0.75, nada rodou), e a rodada acima foi feita com `load1/nproc 0.00` lido pelo cgroup, sem teto atingido.
