---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-specs-m4-m20
commit: 310b87b09fe5e1dd48fc3d523364d2f1f84ec035
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 (E1.2938), PR 1598, primeira rodada no head 310b87b0

Classe T, só review. Diff do PR contra a `develop` (merge-base `dd93e13f`): duas linhas de spec em `tests/mutantes/` e um fragmento em `changelog.d/`, sem código de produção.

afrouxamento real: não

## Parecer
Aprovado. As duas specs voltam a mutar a guarda que declaram e a citar um teste que existe e mata o mutante.

- **`tests/mutantes/d12-medida-e3b.json`, guarda "a release atual é o merge que nenhuma tag v* contém".** O `arquivo:` passa de `bin/forge-check` para `bin/forge_medidas.py`. O trecho `if not dentro:` está em `bin/forge_medidas.py:94`, dentro do laço da medida da release, que é a guarda descrita. Em `bin/forge-check` o mesmo texto só aparece em `bin/forge-check:5246`, que é o "delta: nenhum arquivo do domínio mudou" do `parecer delta`. A spec antiga mutava uma guarda alheia. O teste declarado (`tests.test_voltas.MedidaDaRelease`) não muda.
- **`tests/mutantes/lote-l08-e16.json`, guarda "arquivo livre não conta como junto" em `bin/forge-check:2330`.** O teste antigo, `TesteEParecerSeparados.test_commits_separados_valem_e_o_review_revalida_o_delta_do_teste`, não existe mais em `tests/test_forge.py`: a classe ficou, o método sumiu. O novo, `tests.test_qa_lote_l08.QaE16TesteEParecer.test_parecer_citando_o_commit_anterior_ao_teste_e_recusado_mesmo_em_commit_separado`, testa o comportamento. Ele monta um commit só com o parecer (arquivo livre), roda o `pr` e afirma `assertNotIn("commitado junto", saida)`. Com o mutante, o parecer conta como "fora", a explicação do junto aparece e o teste falha. Não lê o texto da fonte.
- **Afrouxamento.** Nenhum. Cada spec continua com um teste, nenhuma guarda sai da lista, e as duas trocas trocam um alvo quebrado (guarda errada, teste inexistente) por um alvo que mata. `tests/config.json` e os invariantes ficam intocados.
- **Mutação.** O `bin/forge-mutante` local recusou por carga da máquina (load1/nproc acima do teto). Não contornei o semáforo e cito o CI do head: `mutação (specs do diff)` passou nas duas specs, com o log dizendo `morreu · bin/forge_medidas.py:94` e `morreu · bin/forge-check:2330`. No local, `python3 -m unittest tests.test_forge_mutante.ConferirTodas` deu 12 testes, OK.
- **Forma.** Os dois commits `fix(mutantes): ...` seguem Conventional Commits em português e o fragmento `changelog.d/v049-diario-specs-m4-m20.md` existe. O `## Critério de reversão` do PR está vazio, mas não pesa: reverter é desfazer duas linhas de JSON.

- ci: 310b87b09fe5e1dd48fc3d523364d2f1f84ec035 verde
`gh pr checks 1598` no head deu `pass` em suíte 10/10, nas duas specs de mutação do diff, em instalação, catraca e bateria (pareceres, passos, verificações longas). Só `bateria (espera parecer)` está pendente. Os jobs de push na develop e a cobertura informativa vêm `skipping`.
