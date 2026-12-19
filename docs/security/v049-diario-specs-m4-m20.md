---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-specs-m4-m20
commit: 310b87b09fe5e1dd48fc3d523364d2f1f84ec035
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049 (E1.2943), PR 1598

Diff lido de dd93e13f (merge-base com a develop) a 310b87b0: `tests/mutantes/d12-medida-e3b.json`, `tests/mutantes/lote-l08-e16.json` e o fragmento `changelog.d/v049-diario-specs-m4-m20.md`. Nenhum código de produção, workflow, dependência nem segredo.

- ci: 310b87b09fe5e1dd48fc3d523364d2f1f84ec035 verde (run 50496907880 no head fc0a9dce, que só acrescenta o parecer de review sobre 310b87b0; suíte 10/10, instalação, bateria, catraca e as duas specs do diff em "mutação (specs do diff)" em pass; só `bateria (espera parecer)` pendente, à espera deste parecer)
- afrouxamento real: não (nenhuma guarda sai nem fica sem teste; as duas specs só voltam a apontar onde a guarda e o teste existem hoje)

Gatilhos: nenhum da `R-SEGURANCA` (specs de `tests/mutantes/` não estão na lista); o parecer sai porque o agregado de pareceres do CI o exige.

## Conferência
- Spec `tests/mutantes/d12-medida-e3b.json`, guarda "a release atual é o merge que nenhuma tag v* contém": o trecho existe uma vez em `bin/forge_medidas.py:94` (movido no refactor c93583d0). O alvo antigo, `bin/forge-check`, só tem o mesmo texto em `:5246`, que é outra guarda (o delta do parecer, "nenhum arquivo do domínio mudou"); a spec antiga mutava o controle errado. Mutação à mão em cópia descartável: o teste `tests.test_voltas.MedidaDaRelease.test_a_piora_da_026_para_a_028_avisa_com_os_numeros_e_a_fonte_e_sai_0` cai com a troca e passa sem ela.
- Spec `tests/mutantes/lote-l08-e16.json`, guarda "arquivo livre não conta como junto" em `bin/forge-check:2330`: o teste antigo da spec não existe mais na árvore (grep sem resultado). O novo, `tests.test_qa_lote_l08.QaE16TesteEParecer.test_parecer_citando_o_commit_anterior_ao_teste_e_recusado_mesmo_em_commit_separado` (`tests/test_qa_lote_l08.py:207`), cai com a troca e passa sem ela.
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas` no 310b87b0: 12 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, mutação à mão em cópia por `git archive` no TMPDIR, sem rede. O `forge-mutante` local não rodou (semáforo da máquina acima do teto); o job de mutação do CI cobre as duas specs. Não usadas: `gitleaks`, `osv-scanner`, `zizmor` (o diff não traz segredo, dependência nem workflow).
