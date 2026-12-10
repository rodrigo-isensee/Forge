---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-desenho-existente
commit: a5468b11080230ec61a71ee5b46107d2a5d27129
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 selo reconhece desenho existente (E1.1325, revalidação E1.1362)

- ci: a5468b11080230ec61a71ee5b46107d2a5d27129 verde

Revalidação incremental e9e60461..04a261e5 (voltas da segurança e do review), só o que `forge-check parecer delta` lista no domínio do QA. Sem suíte nem mutação rodadas aqui: o CI do head está verde (suíte 1 a 10, teto de pulados, instalação, passos, verificações longas, pareceres), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo. A mutação oficial do head (mutante-1382.log, rc=0, 19 de 19 morreram, SDE-M20 incluso) é a citada no brief.

Escopo da 1.ª rodada: diff do head contra a develop (`bin/forge-check`, `bin/forge-testes`, três specs de mutantes, `tests/test_selo_desenho_existente.py`, fragmento do changelog).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief que escreve desenho novo para cartão que já tem desenho reprova | `test_t1`, `FimAFim.test_desenho_novo_reprova` | n/a | passou |
| Citar o desenho no `## Ler` ou `## Entregar` dispensa; só no `## Fora do escopo` não dispensa | `test_t2`, `test_t8`, `FimAFim.test_desenho_citado_no_entregar_sela` | seção da citação | passou |
| Regravar o próprio desenho não reprova nem o lê | `test_t3` (dois) | o próprio caminho | passou |
| Brief sem desenho no Entregar não é tocado | `test_t4` | n/a | passou |
| Cartão só do quadro, por palavra inteira, vindo do pedido e não do brief | `test_t5`, `test_id_fora_do_quadro_nao_conta`, `test_id_so_no_brief_nao_conta` | família de ID (EXT-10, EXT-1-B) | passou |
| Link e FIFO não são lidos nem travam o selo | `test_t6` (arquivo), `test_t6_pasta_de_desenho_que_e_link_para_fora_nao_e_lida` (pasta, novo), `FimAFim.test_fifo_na_pasta_de_desenho_nao_trava` | arquivo não regular; pasta fora da base | passou |
| Desenho só em raiz de brief reprova | `test_t7` | raiz extra | passou |
| Tetos: 10 cartões e 400 desenhos por pasta avisam sem reprovar | `test_mais_de_10_cartoes...`, `test_pasta_alem_do_teto...` | máximo e logo acima | passou |

## Delta e9e60461..04a261e5
- `bin/forge-check:10483`: a pasta de desenho que é link para fora da base é pulada. Teste novo `test_t6_pasta_de_desenho_que_e_link_para_fora_nao_e_lida`, guardado pelo mutante da spec 1 do pedido que troca a guarda por `if False` (morreu no log oficial).
- `bin/forge-check:10508`: a leitura passou a um desenho por vez, sem guardar o texto, com o primeiro desenho por cartão. A dispensa pelo nome citado e a regra de não ler o próprio desenho seguem cobertas por `test_t2`, `test_t3` (dois) e `test_t8`. O mutante da guarda do próprio desenho saiu da spec porque a dispensa por citação o cobre; as specs foram reescritas para as linhas novas e todas morreram no log oficial.
- Módulo `tests.test_selo_desenho_existente` na cópia de revisão: 17 testes, OK.

Vermelho antes do verde (`forge-testes --vermelho origin/develop --modulos test_selo_desenho_existente`):

```
vermelho: base=6fd94d030629 head=04a261e569d9 módulos=test_selo_desenho_existente
tests.test_selo_desenho_existente.Unidade.test_t6_pasta_de_desenho_que_e_link_para_fora_nao_e_lida · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=16
```

O único que passa na base é `FimAFim.test_desenho_citado_no_entregar_sela`, teste negativo (o selo continua selando), esperado. Os 16 restantes provam a regra.

## Delta c143b24f..a5468b11 (E1.1482)
O c143b24f só trouxe a develop; o delta próprio é `tests/mutantes/v049-selar-desenho-existente-3.json` e `tests/test_selo_desenho_existente.py` (sem código de produção novo). Sem suíte nem mutação rodadas aqui; o CI do head está verde fora `bateria (espera parecer)` (espera este parecer).
- SDE-M21: `excedeu or ...` vira `False or ...` (um operando); morre por asserção de `test_pasta_alem_do_teto_avisa_mesmo_com_pasta_lida_depois`.
- SDE-M22: o segundo operando vira `False` (um operando); morre por `test_pasta_alem_do_teto_avisa_e_nao_le_o_excedente`.
- SDE-M23: `_ler_regular(...)[0]` vira `None` (um operando); morre por `test_t1_desenho_novo_de_cartao_com_desenho_reprova`.
- SDE-M24: `or ""` vira `or None` (um operando); morre por `test_t6_link_no_lugar_do_desenho_nao_e_lido`.
- Mutação oficial (`/root/.forge-contrib/mutante-1382.log`, rc=0, 23 morreram): SDE-M21 a M24 constam `morreu`, sem marca de erro (morte por asserção).
- Teste novo: com a pasta além do teto e outra pasta lida depois, o aviso permanece; é o que o M21 quebra.

Vermelho antes do verde (`forge-testes --vermelho origin/develop --modulos test_selo_desenho_existente`):

```
vermelho: base=ecbe080f9b2c head=a5468b110802 módulos=test_selo_desenho_existente (restrito por --modulos)
tests.test_selo_desenho_existente.Unidade.test_pasta_alem_do_teto_avisa_mesmo_com_pasta_lida_depois · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=17
```
