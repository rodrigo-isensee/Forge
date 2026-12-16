---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-promover-frontmatter-leitor
commit: ea9e892edbececf3315fb1107ab85fa5320ba4be
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 promover-frontmatter-leitor, volta E1.2436 (E1.2451, PR 1540)

- ci: ea9e892edbececf3315fb1107ab85fa5320ba4be verde
`gh pr checks 1540` no head: tudo concluído e verde (suíte 10 partes, três jobs de mutação das specs do diff, teto de pulados, instalação), fora `bateria (espera parecer)`, que espera este parecer. A 1.ª rodada (aprovada em c11f6ed6, E1.2428) segue valendo no que o delta não tocou; aqui só o delta da volta.

## Delta lido (`forge-check parecer delta`)
Intervalo c11f6ed6..ea9e892e no domínio do QA: `scripts/promover-homolog.py` (leitura crua do parecer, corte só no LF, lista malformada, separador que não é LF), `tests/test_promover_homolog.py` (3 testes novos), as duas specs de mutantes, `bin/forge-testes` (mapa do forge-check) e o fragmento do changelog.

## Critério → teste → resultado
| Critério (E1.2436) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Separador que não é LF antes do `---` (CR solto, VT, FF, FS, GS, RS, NEL, U+2028, U+2029) não esconde `parecer: reprovado`; a promoção para | `Pareceres.test_contrato_zero_com_separador_que_nao_e_lf_segue_parando` (subTest por separador) | cada separador do splitlines | passou; cai na base |
| CRLF em todas as linhas segue fora da conta (os dois leitores concordam) | `Pareceres.test_contrato_zero_com_crlf_em_todas_as_linhas_segue_fora_da_conta` | CRLF uniforme | passou (guarda de regressão: passa na base, esperado) |
| Mesmo veredito do `ler_frontmatter` do forge-check em 12 formas, incluindo lista sem `]` e sem `[` | `LeitoresConcordam.test_mesmo_veredito_que_o_forge_check` | lista malformada, indentada, maiúscula, repetida, sem fechamento | passou; cai na base |
| Fecha o A1 recomendado da 1.ª rodada (regra e regex das duas fontes presas por teste) | o mesmo `LeitoresConcordam` | divergência entre as fontes | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho c11f6ed64a5bee8d11b0af017f87673618835a27 --modulos tests.test_promover_homolog` (rc=0):
```
vermelho: base=c11f6ed64a5b head=ea9e892edbec módulos=test_promover_homolog (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-promover-frontmatter-leitor.md, docs/qa/v049-promover-frontmatter-leitor.md, docs/reviews/v049-promover-frontmatter-leitor.md, docs/security/v049-promover-frontmatter-leitor.md, scripts/promover-homolog.py
tests.test_promover_homolog.LeitoresConcordam.test_mesmo_veredito_que_o_forge_check · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.Pareceres.test_contrato_zero_com_separador_que_nao_e_lf_segue_parando · H=ok · B=falha · prova (asserção)
```
O teste de CRLF uniforme passa na base e não entra como prova (guarda de regressão, declarada acima).

## Mutação (rodada local, delta da volta)
`bin/forge-mutante tests/mutantes/v049-promover-frontmatter-leitor.json tests/mutantes/v049-promover-frontmatter-leitor-2.json --base c11f6ed64a5bee8d11b0af017f87673618835a27` (rc=0), `base=c11f6ed64a5bee8d11b0af017f87673618835a27 mb=c11f6ed64a5bee8d11b0af017f87673618835a27 rev=ea9e892edbececf3315fb1107ab85fa5320ba4be`; os 13 mutantes das duas specs morreram, os seis novos da volta, por guarda:
- `scripts/promover-homolog.py:103` linha com mais de um separador é erro: morreu
- `scripts/promover-homolog.py:102` corte só no LF: morreu
- `scripts/promover-homolog.py:110` lista malformada é erro: morreu
- `scripts/promover-homolog.py:151` parecer lido cru: morreu
- `scripts/promover-homolog.py:71` decodificação da saída crua: morreu
- `scripts/promover-homolog.py:68` `text=not cru` no subprocess: morreu
Conferência da lista contra o diff: cada linha de guarda mudada (corte no LF, teste de separador, condição de lista, `cru` em `git` e em `mostrar`, leitura crua em `conferir_pareceres`) tem mutante; as specs também passaram no CI do head.

## Janela de carga
Cgroup `cpu.stat` (sem `cpu.pressure`): início usage_usec 33684164190, nr_throttled 57074; fim da rodada do vermelho usage_usec 34298528481, nr_throttled 57210; fim dos mutantes usage_usec 34448514377, nr_throttled 57213. Carga baixa; sem veredito de velocidade pedido.
