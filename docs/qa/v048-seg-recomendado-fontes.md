---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-seg-recomendado-fontes
commit: 6ac0e9211dfdc7bfc95d06b4f80bb4969583a071
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-seg-recomendado-fontes (E14.456)

- ci: 6ac0e9211dfdc7bfc95d06b4f80bb4969583a071 vermelho (suíte partes 3/5 e 5/5 falham; `bateria` falha por consequência)

## Achados
- A1 (bloqueante) docs/regras/R-SEGURANCA.md:15 · a frase nova do "O que bloqueia" leva a regra a frase_max 53 (teto 46) e frase_media_x10 195 (teto 176): test_metricas_texto.test_nenhuma_metrica_passa_do_teto cai, no CI e local. Encurtar ou dividir a frase; não subir o teto
- A2 (bloqueante) agents/security-engineer.md:17 · o texto novo leva o agente a 6788 caracteres (teto 6645): test_orcamento_instrucao.test_nenhum_agente_passa_do_teto cai, no CI e local. Mover o detalhe para skill ou encurtar; não subir o teto

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| As 3 fontes dizem o mesmo que o passo 6 | RecomendadoNaoExploravel.test_as_tres_fontes_trazem_o_passo_6 | texto exato por arquivo | passou (cai na base) |
| Explorável segue voltando; só o revisor marca | RecomendadoNaoExploravel.test_so_o_revisor_marca_e_o_exploravel_segue_voltando | R-SEGURANCA | passou (cai na base) |
| Fontes não copiam a frase uma da outra | RecomendadoNaoExploravel.test_os_textos_nao_copiam_a_frase_um_do_outro | duplicação | passou (guarda negativa, passa na base) |
| Orçamento do núcleo (Propósito saiu) | test_metricas_texto, test_orcamento_instrucao | teto de frase e de agente | FALHOU (A1, A2) |
| AntiDuplicacao, RegrasInviolaveis | tests.test_forge (5 testes) | n/a | passou |
| test_jarvis_nucleo, test_achado_teto_doc | 57 testes | n/a | passou |

## Execução
`bin/forge-testes --vermelho 1e2ac34505f7 --modulos test_achado_teto_doc`:
```
vermelho: base=1e2ac34505f7 head=6ac0e9211dfd módulos=test_achado_teto_doc
RecomendadoNaoExploravel.test_as_tres_fontes_trazem_o_passo_6 · H=ok · B=falha · prova (asserção)
RecomendadoNaoExploravel.test_so_o_revisor_marca_e_o_exploravel_segue_voltando · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=9; prova (asserção)=2
```
Mutação: sem código executável no diff (só texto e teste); n/a.
