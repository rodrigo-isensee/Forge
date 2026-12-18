---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 91fb3d84ee0e7373cc253e63680f98ad0b0f6adb
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049-mescla-automatica-c3 (E1.2741, PR 1586, revalidação da volta 1 e da volta de CI)

afrouxamento real: não (a volta só aperta o `--disparo`: o parecer passa a ser o da branch e do pedido, lido como o `forge-check`; nada sai, e sem a opção nada muda).

Revalidação só do delta de `c433908118aadbc2831bdd0807019ac715c5c303` a `91fb3d84ee0e7373cc253e63680f98ad0b0f6adb` (`forge-check parecer delta`: `bin/forge-fechar`, os dois JSON de mutantes e `tests/test_fechar_automatico.py`). Os dois bloqueantes anteriores (leitura do parecer de outro corte e arquivo vazio da branch caindo no do pedido) estão fechados.

- ci: 91fb3d84ee0e7373cc253e63680f98ad0b0f6adb verde

## Critério → teste → resultado
| Critério (RB5 / CA8, CA9) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer escolhido por branch e pedido do frontmatter, nunca por nome | `test_parecer_de_outra_branch_com_o_nome_do_pedido_nao_vale`, `test_parecer_de_branch_de_nome_parecido_ou_de_outro_pedido_nao_vale` | branch de outro corte, prefixo da branch, outro pedido | passa |
| Arquivo vazio da branch não recua ao do pedido | `test_arquivo_vazio_da_branch_nao_cai_no_do_pedido` | arquivo vazio | passa |
| O mais novo vale, em qualquer nome, como no `forge-check pr` | `test_parecer_da_branch_noutro_nome_vale_como_no_forge_check_pr`, `test_riscos_aceitos_vigente_noutro_nome_vence_o_aprovado_antigo`, `test_qa_mais_novo_com_aceite_do_dono_noutro_nome_para` | dois pareceres, data mais nova com riscos-aceitos ou aceite do dono | passa |
| `campo_fm` lê como o `forge-check` (espaço opcional, aparado, chave repetida inválida) | `test_campos_sem_espaco_depois_dos_dois_pontos_valem_como_no_forge_check`, `test_outro_veredito_...` (valor aparado), `test_veredito_repetido_...`, `test_aceite_repetido_...` | `chave:valor`, espaço e tab ao fim, chave repetida | passa |
| Parecer sem frontmatter, ausente ou só veredito no corpo para (CA8) | `test_parecer_sem_frontmatter_para`, `test_parecer_ausente_no_head_para_sem_merge`, `test_veredito_so_no_corpo_nao_vale` | sem `---`, sem fechamento, linha no corpo | passa |
| Aceite do dono, bug médio ou baixo aberto para (CA9) | `test_aceite_do_dono_no_parecer_para`, `test_bug_medio_aberto_de_qa_para` | aceite sim, contagem não zero | passa |

## Evidência
- Testes do módulo, rodados à mão no head: `python3 -m unittest tests.test_fechar_automatico` (56 testes, OK). Sonda direta do `campo_fm` reescrito: `parecer:  aprovado <tab>` devolve `aprovado`; `aceite_usuario:sim` devolve `sim`; chave repetida devolve `#2`; ausente devolve `#0`.
- SC2015: `shellcheck bin/forge-fechar` sem aviso (a escolha do parecer não tem mais `A && B || C` solto).
- Mutantes (2 specs, `bin/forge-mutante tests/mutantes/v049-mescla-automatica-c3.json tests/mutantes/v049-mescla-automatica-c3-2.json --processos 3`, rodados por mim no head): todos os 23 mutantes `morreu`, nenhum sobrevivente; saída: `M1 … M24 · morreu · bin/forge-fechar:<linha>` (sem M18, retirado porque a guarda do fallback ao pedido deixou de existir). Há mutante para as guardas novas: branch igual, pedido igual, o mais novo, a busca no head por qualquer nome e o espaço opcional do `campo_fm`; as linhas de guarda mudadas no diff têm todas mutante. O check-run `mutação (specs do diff)` do mesmo sha também está `pass`.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_fechar_automatico`, saída 0: `contagem: não prova (passa na base)=39; prova (asserção)=17` (os testes novos da volta, como `test_riscos_aceitos_vigente_noutro_nome_vence_o_aprovado_antigo` e `test_qa_mais_novo_com_aceite_do_dono_noutro_nome_para`, aparecem `H=ok · B=falha · prova (asserção)`).
- CI: `gh pr checks 1586` no head 91fb3d84 (confere com `headRefOid`): suíte 1/10 a 10/10, instalação, mutação, teto de pulados, catraca e conferência concluídos e verdes; só `bateria (espera parecer)` pendente, que espera este parecer.
- Janela de carga: não aplicável (não é teste de velocidade nem E2E).
