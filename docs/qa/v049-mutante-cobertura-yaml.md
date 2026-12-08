---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 07cb3980dc2125c5ee61acb4d41bc30db58c125b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-mutante-cobertura-yaml (E1.957, PR 1319)

- ci: 07cb3980dc2125c5ee61acb4d41bc30db58c125b verde

## Achados
- A1 (recomendado) bin/forge-mutante:791 · `"if":` ou `'run':` entre aspas, `{if: x}` em fluxo, `&a {if: x}` e `? if` escapam do bloco de guarda e saem como texto sem mutante, rc 0 (o rc de hoje, sem endurecer); o limite "sem parser" está só no docstring, não na ajuda.

## Critério → teste → resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `if:`/`run:` novo é guarda; coberta ou sem mutante rc 1 | test_yaml_if_novo_sem_mutante_sai_1_e_com_mutante_sai_coberta | `- if:`, `.yaml` | passou |
| bloco `run: \|` sai uma vez, 1.ª linha nova | test_yaml_bloco_de_run_sai_uma_vez_pela_primeira_linha_nova | bloco, 2 chaves seguidas | passou |
| comentário, `name:`, `with:`, `ifx:` são texto, fora do rc | test_yaml_outra_chave_e_comentario_saem_como_texto | `# if:`, `#run:` | passou |
| tabulação col. 0 = não coberto; YAML estranho não quebra; shell intocado | test_yaml_com_tabulacao_ou_invalido_nao_quebra | `if: [` inválido | passou |
| rc só endurece | leitura: só `sem mutante` de guarda vira rc 1 (linha 1071); tabulação passa de texto (rc 0) a não coberto (rc 0) | n/a | passou |

## Cenários e resultado real
- Cópia própria, head 07cb3980 = head do PR. `python3 -m unittest tests.test_forge_mutante.Cobertura`: 64 testes OK.
- Mutantes, `FORGE_SUITE_PROCS=1 bin/forge-mutante tests/mutantes/v049-mutante-cobertura-yaml.json`: M1 a M8 `morreu`, rc 0.
- `bin/forge-mutante --cobertura --base 74eae991`: as 8 linhas de guarda novas (800, 802, 804, 805, 829, 831, 834, 846) `coberta`; nenhuma sem mutante.
- Vermelho, `bin/forge-testes --vermelho 74eae991 --modulos test_forge_mutante`: `contagem: não prova (passa na base)=199; prova (asserção)=4` (os 4 testes novos).
- Sonda direta de `guardas_do_yaml`: `if :` com espaço, `- - if:`, `run: >`, `run:` sem valor e âncora com `if:` em linha própria são guarda; aspas, fluxo e `? if` não (A1).
- CI: `gh pr checks 1319` no head 07cb3980: tudo pass; só `bateria (espera parecer)` pendente, que espera este parecer.
