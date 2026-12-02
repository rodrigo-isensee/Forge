---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-so-quando-afrouxa
commit: 9ae86dd17f484e215ad04fbf33de0bb6466180ca
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 catraca pede o rótulo `afrouxa-regra` só quando afrouxa (E14.1051, etapa E14.1068)

- ci: 9ae86dd17f484e215ad04fbf33de0bb6466180ca verde

Escopo: diff contra a `develop` (`90c0f0e9`): `tests/catraca.py` (+102), `tests/test_catraca_so_quando_afrouxa.py`, 4 specs de mutantes e o fragmento do changelog. As obrigações são os casos A1 a A12 do modelo de ameaças (`docs/security/catraca-rotulo-so-afrouxa.md`); não há especificação UX nem contrato de API.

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
| A9 guarda movida para módulo novo | test_a9_guarda_movida_para_modulo_fora_dos_protegidos_pede_o_rotulo; test_a12_nome_novo_de_modulo_ja_importado_... | `import` novo e `DINAMICOS` | passou; leitura de arquivo, processo e reflexão novos agora pedem o rótulo (test_a9_guarda_lida_rodada_ou_por_reflexao_pede_o_rotulo) |
| A10 núcleo e dia a dia juntos | test_a10_nucleo_e_dia_a_dia_juntos_fica_so_a_violacao_do_nucleo | núcleo nunca dispensado | passou |
| A11 `DIA_A_DIA` maior no head; arquivo fora dos acompanhantes | test_a11_dia_a_dia_maior_...; test_a11_arquivo_fora_...; test_dia_a_dia_e_fechada_e_fora_das_monotonicas | lista da base, fechada | passou |
| A12 parecer commitado depois do status | test_a12_parecer_commitado_depois_do_status_mantem_a_dispensa | origem = ancestral só com pareceres | passou |
| A12 endurecer com fixture nova e parecer válido passa | test_a12_endurecer_...; test_a12_forge_tamanho_...; test_a12_pela_linha_de_comando_sai_verde; test_a12_merge_com_o_head_do_pr_no_segundo_pai_... | caso legítimo, merge com 2.º pai | passou |

## Revalidação da volta 1 (E14.1101, head 9ae86dd1)
- Delta lido por `forge-check parecer delta`: `tests/catraca.py`, os testes, specs `-3` e `-5` e o fragmento do changelog.
- ci: `gh pr checks 1101` no `Revisar-sha`: tudo verde fora `bateria (espera parecer)`, `bateria` e `catraca`, que esperam o parecer ou o rótulo.
- A1 fechado. Sonda de `_usos` (`python3 -I`, fora do diff, base com e sem o nome): `Path.read_text`, `open`, `json.load`, `getattr(os,'system')` e `os.popen` novos dão `False` (pedem o rótulo); diff sem uso novo dá `True`. Resíduo sem achado: `readlines`, `fdopen` e `iterdir` isolados não contam, mas exigem um `open` ou handle que já conta.
- Vermelho antes do verde: `bin/forge-testes --vermelho 3b2086bff925b16d1e2ea7ce5620be5bf5ec28a4 --modulos test_catraca_so_quando_afrouxa` saiu 0: `vermelho: base=3b2086bff925 head=9ae86dd17f48`; `test_a9_guarda_lida_rodada_ou_por_reflexao_pede_o_rotulo` e `test_a12_parecer_commitado_depois_do_status_mantem_a_dispensa` `H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=24; prova (asserção)=2`. Suíte do módulo: 26 testes OK.
- Cobertura: `bin/forge-mutante --cobertura --base 90c0f0e98fbc...` só linhas `coberta`.
- Mutantes: `bin/forge-mutante --processos 4` sobre as 5 specs (`v048-catraca-so-quando-afrouxa`, `-2`, `-3`, `-4`, `-5`) saiu 0; 35 mutantes (CSA1 a CSA35), todos `morreu`, sem sobrevivente nem equivalente.
- Limite assumido, não defeito: o hook não roda sobre o corpus; afrouxar a lógica sem tocar fixture depende do `afrouxa: não` da segurança (C8).
