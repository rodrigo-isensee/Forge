---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-so-quando-afrouxa
commit: 3b2086bff925b16d1e2ea7ce5620be5bf5ec28a4
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 catraca pede o rótulo `afrouxa-regra` só quando afrouxa (E14.1051, etapa E14.1068)

- ci: 3b2086bff925b16d1e2ea7ce5620be5bf5ec28a4 verde

Escopo: diff contra a `develop` (`90c0f0e9`): `tests/catraca.py` (+102), `tests/test_catraca_so_quando_afrouxa.py`, 4 specs de mutantes e o fragmento do changelog. As obrigações são os casos A1 a A12 do modelo de ameaças (`docs/security/catraca-rotulo-so-afrouxa.md`); não há especificação UX nem contrato de API.

## Achados
- A1 (bloqueante) tests/catraca.py:1373 · `_usos` só conta `import` e `DINAMICOS`: leitura nova (`Path(..).read_text()`, `open`, `json.load` de arquivo novo em `docs/` ou `tests/`) em `hooks/conformidade.py` mantém a dispensa; A9 do modelo diz "importa ou lê". Sonda em Execução.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 parecer só no arquivo do head | test_a1_parecer_so_no_arquivo_do_head_nao_vale | arquivo do head não vale | passou |
| A2 status de outra conta ou comentário editado | test_a2_status_de_outra_conta_ou_comentario_editado_nao_vale | conta aceita; hash do corpo | passou |
| A3 parecer de commit anterior | test_a3_parecer_de_commit_anterior_nao_vale | `commit:` igual ao head | passou |
| A4 `afrouxa:` repetida, sem acento, em bloco de código; forjado com data maior; texto diferente do conferido | test_a4_linha_afrouxa_repetida_..., test_a4_parecer_forjado_..., test_a4_texto_lido_diferente_... | uma só linha `afrouxa:` | passou |
| A5 reprovado ou riscos-aceitos | test_a5_reprovado_ou_riscos_aceitos_nao_vale | só `aprovado` | passou |
| A6 `ramo` vazio ou outro, API que falha, head que não é o do PR | test_a6_ramo_vazio_..., test_a6_head_do_pr_..., test_diff_que_falha_... | falha fechada | passou |
| A7 apagado, renomeado, symlink, modo | test_a7_hook_apagado_renomeado_link_ou_modo_mudado_pede_o_rotulo; test_link_simbolico_nos_acompanhantes_... | só `M` comum, mesmo modo | passou |
| A8 fixture trocada ou `-libera` nova (C6, C7) | test_a8_...; test_c6_... (renome com o mesmo conteúdo mantém) | conteúdo, não nome | passou |
| A9 guarda movida para módulo novo | test_a9_guarda_movida_para_modulo_fora_dos_protegidos_pede_o_rotulo; test_a12_nome_novo_de_modulo_ja_importado_... | `import` novo e `DINAMICOS` | passou nos casos testados; leitura de arquivo novo fica de fora (A1 dos achados) |
| A10 núcleo e dia a dia juntos | test_a10_nucleo_e_dia_a_dia_juntos_fica_so_a_violacao_do_nucleo | núcleo nunca dispensado | passou |
| A11 `DIA_A_DIA` maior no head; arquivo fora dos acompanhantes | test_a11_dia_a_dia_maior_...; test_a11_arquivo_fora_...; test_dia_a_dia_e_fechada_e_fora_das_monotonicas | lista da base, fechada | passou |
| A12 endurecer com fixture nova e parecer válido passa | test_a12_endurecer_...; test_a12_forge_tamanho_...; test_a12_pela_linha_de_comando_sai_verde; test_a12_merge_com_o_head_do_pr_no_segundo_pai_... | caso legítimo, merge com 2.º pai | passou |

## Execução
- ci: `gh pr checks 1101` no sha acima: tudo verde fora `bateria (espera parecer)`, `bateria` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo; as 10 partes da suíte, `catraca` e `catraca (conferência)` passaram.
- Vermelho antes do verde: `bin/forge-testes --vermelho 90c0f0e98fbc38e2c8834ddee1ffd6b5cb178b58 --modulos test_catraca_so_quando_afrouxa` saiu 0: `vermelho: base=90c0f0e98fbc head=3b2086bff925 módulos=test_catraca_so_quando_afrouxa`; 24 testes `H=ok · B=erro · prova (API ausente)`, `contagem: prova (API ausente)=24`. Prova só a ausência da API; o poder de cada guarda está nos mutantes.
- Cobertura: `bin/forge-mutante --cobertura --base 90c0f0e98fbc...` lista só linhas `coberta`; nenhuma linha de guarda mudada sem mutante.
- Mutantes: `bin/forge-mutante --processos 4` sobre as 4 specs (`v048-catraca-so-quando-afrouxa.json`, `-2`, `-3`, `-4`) saiu 0; 29 mutantes (CSA1 a CSA29), todos `morreu`, sem sobrevivente nem equivalente.
- Sonda de `_usos` (`python3 -I`, fora do diff): leitura nova de arquivo dá `True` (dispensa mantida); `getattr(os,'system')` e `import sys` novo dão `False`.
- Limite assumido, não defeito: o hook não roda sobre o corpus; afrouxar a lógica sem tocar fixture depende do `afrouxa: não` da segurança (C8).
