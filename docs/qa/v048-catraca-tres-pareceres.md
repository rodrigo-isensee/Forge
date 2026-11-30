---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-tres-pareceres
commit: e8ebfbc1d23a84ab16b0cafd0fabca303e48aebd
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 (E14.746), #1057 três pareceres em todo PR para a develop (E14.727)

Classe C, sem UX. Domínio: `tests/catraca.py` (`_pareceres_e_espera`, `exigir_os_tres`), `tests/test_catraca.py`, spec de mutantes. O `bin/forge-check` não muda.

- ci: e8ebfbc1d23a84ab16b0cafd0fabca303e48aebd verde

## Critério → teste → resultado
Sem especificação UX; o critério é o ponto do brief e a decisão do dono (#1046, opção 1).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Todo PR para a develop exige review, QA e segurança, sem arquivo sensível | `Pareceres.test_pr_para_a_develop_sem_arquivo_sensivel_e_sem_parecer_barra`, `..._exige_cada_um_dos_tres` | doc comum (`docs/x.md`), um tipo ausente por vez | passou; vermelho na base (asserção ou API ausente) |
| Espera amarela igual (ausente ou desatualizado = rc 3; reprovado = rc 1) | `EsperaNaoEVermelho.*_na_develop`, `Pareceres.test_..._e_so_espera` | ausente vs reprovado | passou; vermelho na base |
| Fora da develop nada muda | os mesmos testes com `roda("melhoria/outra")` | base de outra branch | passou (não regride) |
| QA não descartado na develop e na homolog | `test_toca_hooks_sem_qa_barra_na_develop_e_na_homolog` | QA ausente em hooks/ | passou; vermelho na base |
| Motivo da segurança sem gatilho | `test_seguranca_ausente_sem_gatilho_diz_o_motivo_da_develop` | gatilho vazio | passou; vermelho na base |
| Testes novos caem na base | `bin/forge-testes --vermelho` | n/a | 20 provam; nenhum sem veredito |

## Provas de QA
- Vermelho: `bin/forge-testes --vermelho cb885d9a5bdbceadc68359a625a458e51c2d0741 --modulos test_catraca` abre com `vermelho: base=cb885d9a5bdb head=0852ebdf22dd`; reverteu à base `changelog.d/v048-catraca-tres-pareceres.md` e `tests/catraca.py`; contagem `prova (API ausente)=9; prova (asserção)=8; sem veredito=1`; rc=2.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-catraca-tres-pareceres.json` rc=0, M1 a M8 mortos (M5 por erro do teste declarado sob o mutante, que passa sem ele). `--cobertura --base cb885d9a5bdb` rc=0: as linhas de guarda mudadas (2189, 2198, 2199, 2200, 2209, 2214, 2221) têm mutante; a isenção do `a.startswith(SENSIVEIS)` é a condição que virou operando, provada pelo M2.
- Leitura do diff: PR com diff vazio segue sem exigência (`if not tocados`); promoções seguem fora do job (`promocao_aceita`); na develop dois arquivos de parecer divergentes do mesmo tipo passam a barrar como no `forge-check pr` (teste mudado, deliberado).
- CI do head: todos verdes fora `catraca (conferência)` (A1), `catraca` e `bateria (espera parecer)` pendente (espera dos pareceres).

## Revalidação da volta 1 (head e8ebfbc1d23a, escopo incremental)
`forge-check parecer delta` listou `tests/catraca.py`, `tests/test_catraca.py`, as duas specs de mutantes, o fragmento do changelog e a ADR 0008 (emenda). A1 e A2 da 1ª rodada resolvidos: A1 pelo corpo do PR (`catraca (conferência)` verde no head); A2 pelo autor.
- Vermelho: `bin/forge-testes --vermelho cb885d9a5bdbceadc68359a625a458e51c2d0741 --modulos test_catraca` abre com `vermelho: base=cb885d9a5bdb head=e8ebfbc1d23a módulos=test_catraca (restrito por --modulos)`; contagem `prova (API ausente)=10; prova (asserção)=10; não prova (passa na base)=456`; nenhum sem veredito; rc=0.
- Mutantes: `bin/forge-mutante --base 0852ebdf22ddfd7da68d61bafb67b8d2797c3307 tests/mutantes/v048-catraca-tres-pareceres.json tests/mutantes/v048-catraca-tres-pareceres-2.json` (linha `base=0852ebdf22ddfd7da68d61bafb67b8d2797c3307 mb=0852ebdf22dd rev=e8ebfbc1d23a`) rc=0: M1 a M11 mortos (M5 por erro declarado; M9 a M11 novos). `--cobertura --base cb885d9a5bdb` rc=0: toda linha de guarda mudada (2201, 2202, 2203, 2212, 2217, 2224, 2229, 2322) tem mutante; `a.startswith(SENSIVEIS)` isenta.
- Leitura do diff: BASES_DE_PROMOCAO em literal confere com `PROMOCOES` por teste; a exceção do dependabot sai só do modo pareceres (regras segue); a emenda da ADR 0008 diz o mesmo.
- CI do head e8ebfbc1d23a: todos os check-runs `success` (bateria pareceres, passos, 3.14, verificações longas, conferência, espera rótulo) ou `skipped` (jobs de push na develop). A catraca fica à espera do rótulo `afrouxa-regra` (do time depois das três revisões), fora do domínio do QA.
