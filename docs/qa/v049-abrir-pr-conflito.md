---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-conflito
commit: 0d41da0ac3fc97781f9149b4307f94e2f866898e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-abrir-pr-conflito (E1.869)

- ci: 0d41da0ac3fc97781f9149b4307f94e2f866898e verde

`gh pr checks 1301` no head: todos os checks concluídos passam (suíte 1/10 a 10/10, catraca, instalação, teto de pulados); só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Conflito com a base não cria o PR e lista até 5 arquivos | `ConflitoComABase.test_branch_em_conflito_sai_1_com_os_arquivos_e_sem_gh` | rc 1 com árvore | passou (cai na base 399f3d81) |
| git que falha (rc 129, rc 1 sem árvore) vira "não consegui provar", sem afirmar conflito | `test_merge_tree_que_falha_nao_vira_conflito_e_nao_abre` | objeto inválido, rc 129 | passou (cai na base) |
| Nome com controle sai sem controle; mais de 5 vira "e mais N" | `test_nomes_sem_controle_e_cortados_em_5` | controle, 5 e 6 arquivos | passou (cai na base) |
| Base andada sem conflito abre o rascunho | `test_base_andada_sem_conflito_abre_o_rascunho` | rc 0 | passou |
| Base começando por traço não vira opção | `test_base_que_comeca_por_traco_nao_vira_opcao` | `--end-of-options` | passou |
| Mutante e catraca seguem na frente do conflito | `test_mutante_e_catraca_seguem_na_frente_do_conflito` | ordem | passou (erro na base) |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_abrir_pr.ConflitoComABase`: 6 testes, OK.
- Vermelho (`bin/forge-testes --vermelho 399f3d81 --modulos test_forge_abrir_pr`, rc 0): `vermelho: base=399f3d816b58 head=099c856076ec módulos=test_forge_abrir_pr`; provam 4 (3 por asserção, 1 por exceção); os 2 que passam na base (sem conflito, base com traço) guardam o caminho feliz e a borda de opção, comportamento que a base já tinha.
- Mutação (`bin/forge-mutante tests/mutantes/v049-abrir-pr-conflito.json`): M1 a M8 morreram, nenhum sobrevivente. `--cobertura --base 399f3d81`: as linhas de guarda mudadas (107, 109, 111, 112 e o main) têm mutante declarado.

## Revalidação incremental (E1.899, delta 099c8560..0d41da0a)
O parecer anterior não tinha achado aberto. O delta (`forge-check parecer delta`: `bin/forge-abrir-pr`, testes, specs de mutantes, changelog) foi reconferido. O CI verde acima é o run 47921303727, de headSha 0d41da0a, concluído com sucesso. O head remoto andou depois para 73a76047 só com pareceres de review e segurança em docs/ (G3.7).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nome em conflito sai sem C1 nem Cf (sonda S1 da segurança) | `test_nome_com_c1_e_formato_invisivel_sai_sem_eles` | U+009B e U+202E | passou; cai na base 099c8560 (prova por asserção) |
| A base e o HEAD vão ao merge-tree depois do `--end-of-options` (A1 do review) | `test_merge_tree_recebe_end_of_options_antes_da_base_e_do_head` | ordem dos argumentos, com git falso | passou |

- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_forge_abrir_pr.ConflitoComABase`: 8 testes, OK.
- Vermelho (`bin/forge-testes --vermelho 099c8560 --modulos test_forge_abrir_pr`, rc 0): `vermelho: base=099c856076ec head=0d41da0ac3fc`; prova (asserção)=1, o teste do C1/Cf. O do `--end-of-options` passa na base, que já levava o argumento; o git falso o torna observável e o M11 o mata.
- Mutação (`bin/forge-mutante tests/mutantes/v049-abrir-pr-conflito.json tests/mutantes/v049-abrir-pr-conflito-2.json`): M1 a M11 morreram, nenhum sobrevivente (M9 em :53, M10 em :103, M11 em :110). `--cobertura --base 099c8560`: linha 103 coberta por M10.
- Furo novo: nenhum. O saneamento cobre C0, DEL, C1 e Cf; Zl e Zp (U+2028/2029) passam, sem efeito de terminal relevante.
