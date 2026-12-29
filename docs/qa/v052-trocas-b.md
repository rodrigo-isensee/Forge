---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-b
commit: 3e29ba703c773be30a7ab82f55b2060b43a378a4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, a troca de texto dos testes falha quando o trecho não existe (PR 1959, E900.794)

- ci: 3e29ba703c773be30a7ab82f55b2060b43a378a4 verde

afrouxamento real: não. Desfeita a troca de `trocar` por `str.replace` e tirado o import, a árvore sintática dos 16 módulos é igual à da base `ec310651ee0971145502711511a7781c49158944`; o apoio `trocar` só acrescenta duas recusas (trecho vazio e trecho ausente). Nenhum controle fica mais fraco. O check `catraca` está verde sem rótulo no PR.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| As 203 trocas não mudam o que os testes provam | comparação da árvore sintática, base contra head, nos 16 módulos | argumentos, ordem das trocas encadeadas e limite de vezes | passou |
| Número de testes e de asserções por módulo igual ao da base | contagem pela árvore sintática (tabela abaixo) | 16 de 16 módulos | passou |
| Trecho ausente faz o teste acusar o sumiço | amostra em cópia descartável: 17 casos, ao menos um por módulo | troca em método, em `setUp`, no nível do módulo e dentro de `lambda` | passou |
| O erro da troca não é engolido pelo código testado | os 2 usos dentro de `lambda` (`tests/test_comparar.py:672`, `tests/test_forge_abrir_pr.py:152`), ambos na amostra | captura de exceção no código sob teste | passou |

## Contagem por módulo (base igual ao head)
| Módulo | Trocas | Testes | Asserções |
|---|---|---|---|
| tests/evals/test_placar.py | 9 | 69 | 202 |
| tests/evals/test_regressao_forma.py | 15 | 31 | 44 |
| tests/test_comparar.py | 10 | 89 | 131 |
| tests/test_conf_escopo.py | 9 | 24 | 41 |
| tests/test_fechar_automatico.py | 7 | 77 | 50 |
| tests/test_forge_abrir_pr.py | 9 | 77 | 215 |
| tests/test_forge_mutante.py | 26 | 240 | 715 |
| tests/test_forge_pareceres.py | 28 | 250 | 382 |
| tests/test_jarvis_forge_base_abertura.py | 7 | 17 | 41 |
| tests/test_mensagem_conferente.py | 8 | 18 | 31 |
| tests/test_portao_diff_proprio.py | 10 | 19 | 28 |
| tests/test_promover_homolog.py | 26 | 90 | 214 |
| tests/test_proximo.py | 9 | 44 | 122 |
| tests/test_selo_confere_cobre.py | 8 | 32 | 43 |
| tests/test_sobreposicao_quadro.py | 15 | 98 | 256 |
| tests/test_volta_conta_pelo_historico.py | 7 | 21 | 62 |

Contagem estática: métodos `test*` e chamadas `assert*` mais comandos `assert`, sem expandir `subTest` nem herança.

## Amostra do trecho ausente
Em um clone descartável no head, o 2.º argumento de uma chamada de `trocar` virou um trecho que não existe. Cada caso rodou um só teste, intacto e depois alterado. Intacto, os 17 saíram com rc 0; alterados, os 17 saíram com rc 1 e a mensagem `trocar: o trecho não existe no texto`.

| Módulo e linha da chamada | Teste |
|---|---|
| test_placar.py:214 | `test_cada_falta_tem_a_sua_linha` |
| test_regressao_forma.py:92 | `test_brief_sem_a_decisao_nova_reprova` |
| test_comparar.py:672 | `test_resposta_que_nao_se_extrai_e_nao_verificavel` |
| test_conf_escopo.py:87 | `test_dois_pedidos_nos_reviews_do_squash_reprovam` |
| test_fechar_automatico.py:344 | `test_veredito_repetido_no_frontmatter_para` |
| test_forge_abrir_pr.py:152 | `test_spec_quebrada_no_commit_e_mexida_so_na_arvore_sai_1_sem_gh` |
| test_forge_mutante.py:1221 | `test_condicao_movida_coberta_noutro_arquivo_sai_movida_e_0_e_a_so_apagada_sai_1` |
| test_forge_pareceres.py:233 | `test_crlf_devolvido_vale` |
| test_forge_pareceres.py:390 | `test_comentario_editado_para_outra_branch` |
| test_jarvis_forge_base_abertura.py:77 | `test_abertura_roda_so_a_forge_copia_da_vigente_isolada_no_forge` |
| test_mensagem_conferente.py:122 | `test_brief_sem_etapa_branch_base_ou_base_sha_recusa_a_entrega` |
| test_portao_diff_proprio.py:88 | `test_b_mudanca_de_conteudo_da_branch_cita_o_arquivo` |
| test_promover_homolog.py:250 | `test_parecer_sem_frontmatter_ou_sem_valor_para` |
| test_proximo.py:345 | `test_etapa_com_4_e_5_digitos_no_m_esta_na_forma` |
| test_selo_confere_cobre.py:22 (nível do módulo) | `test_s1_cobre_de_outra_etapa_esconde_a_decisao` |
| test_sobreposicao_quadro.py:516 | `test_cartao_em_duas_secoes_recusa_sem_fundir` |
| test_volta_conta_pelo_historico.py:82 | `test_link_para_o_proprio_nao_sai_da_contagem` |

A amostra cobre uma chamada por caso, não as 203. As demais se apoiam no mesmo apoio `trocar` e na comparação da árvore sintática.

## Execução local e CI
- `python3 -B -m unittest test_proximo`: 44 testes, OK.
- `python3 -B -m unittest test_forge_pareceres`: 250 testes, OK.
- Nos outros 14 módulos, à mão, só o teste da amostra; a suíte inteira é a do CI do head (10 partes verdes, `catraca` e `mutação (specs do diff)` verdes). Pendente só o check que espera o parecer.
- Vermelho antes do verde pelo `forge-testes`: não se aplica, o diff não traz teste nem regra nova. A prova de que a troca acusa é a amostra acima.
- Sem spec de mutantes nova: o diff não muda linha de guarda de `bin/`, `hooks/` nem `.githooks/`.
