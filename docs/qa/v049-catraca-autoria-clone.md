---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: 1bc1c782382ea0ad605c2ff0eff7c64d9f409baf
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 · PR-3b autoria do parecer em clone da área (PR 1417, E1.1710, rodada 4)

- ci: 1bc1c782382ea0ad605c2ff0eff7c64d9f409baf verde

`gh pr checks 1417` no head 1bc1c782 (`gh pr view --json headRefOid` confirma o head; nenhum commit depois dele): suíte 1 a 10/10, instalação, árvore já provada, teto de pulados, `bateria (pareceres)`, `(passos)`, `(verificações longas)`, `(python 3.14)` e `catraca (conferência)` passam. Ficam fora, como o brief manda, `bateria` e `catraca` (esperam parecer e rótulo do dono).

## Escopo e delta
Rodada 4, só o delta da volta 4 (`forge-check parecer delta`, bed8a7b0..1bc1c782: `bin/forge-check`, `tests/mutantes/v049-e1819-3b-8.json`, `tests/test_autoria_clone.py`):
- `origin_do_forge` (bin/forge-check:1565-1573): o clone é o Forge se o `origin` dele é o `repository` do manifesto do plugin que roda (âncora fixa, fora do controle do clone), ou se âncora ou `origin` estão ilegíveis (falha fechada); a lista de clones da área com o mesmo `origin` virou só um "ou" a mais. Nenhum teste removido nem enfraquecido: o diff do teste só acrescenta (`area_sem_o_forge`, 78 linhas, 9 subTests em T1, e o `self.ancora` do setUp).
- D-4 do dono (só cópias da área liberada do mesmo repositório): conferida no código e nos casos. Um clone com `origin` diferente da âncora só é o Forge se um clone da área tem o mesmo `origin` dele; o acréscimo só recusa, nunca libera (âncora ou `origin` ilegível recusa por autoria em vez de ler o registro). O caso "âncora de outro repositório com a área com o Forge" prova o "ou" da área. Dentro da D-4.
- Linha `teto:` no corpo do PR: `teto: excedido, 171 linhas, o corte em dois PRs quebra a suíte ...` com motivo e a explicação dos 8 a mais; `catraca (conferência)` passa no head.
- A conferência de que a âncora fecha S1 a S3 do hook e o resíduo do projeto é da segurança (`R-SEGURANCA`), fora deste parecer.

## Execução
- Vermelho, `bin/forge-testes --vermelho bed8a7b0 --modulos test_autoria_clone`: `vermelho: base=bed8a7b02f32 head=1bc1c782382e`; `contagem: não prova (passa na base)=29; prova (asserção)=1`, nenhum teste cai no HEAD (H=ok em todos). O que prova é `PublicarForaDaAreaOuRastreado.test_publicar_clone_fora_da_area_ignora_registro_proprio` (B=falha), que carrega os 9 subTests (S1 a S3, âncora ilegível, `origin` ilegível, o "ou" da área). Os 29 são testes já existentes, sem mudança de comportamento.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-e1819-3b-8.json` recusado pela carga (`o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`). À mão, um por vez, na cópia do head, trocando a linha `if not ancora or not meu or meu == ancora:` e rodando o teste declarado (cópia restaurada ao fim, árvore limpa):
  - controle · `OK`
  - 3B-M61 (`False or not meu or ...`) · morreu, `FAILED (failures=3)`
  - 3B-M62 (`not ancora or False or ...`) · morreu, `FAILED (failures=1)`
  - 3B-M63 (`... or False`) · morreu, `FAILED (failures=9)`
  - 3B-M64 (`if False:`) · morreu, `FAILED (failures=9)`
  Um mutante por operando da condição; nenhum sobrevive. Os mutantes anteriores (3B-M14 a M60) não mudaram no delta, e o teste que os mata não perdeu asserção.
- `forge-check docs --base develop`: `docs: ok`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do review / A3 da segurança: com a área sem o Forge legível (origin trocado, área vazia, config ambígua), o clone do Forge não publica com registro forjado (S1, S2 no `.forge/wt` com `versao`; S3 fora da área com `.forge/versao` próprio) | `PublicarForaDaAreaOuRastreado.test_publicar_clone_fora_da_area_ignora_registro_proprio`, `area_sem_o_forge`, 6 subTests | área vazia, `origin` trocado, `[remote "origin"]` duplicado | passa; cai na base; M63, M64 |
| Âncora ilegível (manifesto sem `repository`): falha fechada | idem, subTest "âncora ilegível" | manifesto sem `repository` | passa; cai na base; M61 |
| `origin` do clone ilegível (sem `origin`): falha fechada | idem, subTest "origin do clone ilegível" | clone sem `origin` | passa; cai na base; M62 |
| O "ou" da área segue valendo (âncora de outro repositório, área com o Forge) | idem, subTest do "ou" da área | D-4: só cópias da área do mesmo repositório | passa; M64 |
| Demais critérios das rodadas 1 a 3 | os 29 outros testes do módulo | os da rodada 3 | passa (H=ok, 30 de 30; CI suíte verde) |

Sem acessibilidade nem E2E (mudança de CLI). Segurança é parecer próprio (`R-SEGURANCA`); este parecer não a declara. A D-4 da ADR 0019 (`afrouxa-regra`) e o rótulo são decisão do dono, fora do portão do QA.
