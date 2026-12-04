---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-i231-volta-bytes-conferidos
commit: f619e4347915a29fbd6fa558185b507471b8288d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 i231-volta-bytes-conferidos (PR 1192, E1.269)

- ci: f619e4347915a29fbd6fa558185b507471b8288d verde

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| AT1 (modelo de ameaças): troca entre a conferência e a contagem reprova | `AtaquesDaContagem.test_troca_entre_conferencia_e_contagem_reprova` (de ponta a ponta pelo `brief selar`) | à mão gravado sobre o nome selado, disco volta ao selado antes da contagem | passou; M1 e M3 matam o caminho |
| AT2: troca em laço nunca aprova o à mão | `test_troca_em_laco_nunca_aprova_o_a_mao` (40 rodadas, 10 s, exige ao menos 1 leitura do à mão) | `os.replace` concorrente | passou no CI; guarda contra laço vazio presente (`assertGreater`) |
| AT3: link para o selado não tira o próprio | `test_link_para_o_selado_nao_tira_o_proprio` (link fixo, troca por link, cópia noutra pasta) | identidade (st_dev, st_ino), link, outra raiz | passou; M1 morreu |
| I-231: o sha conferido vem dos bytes lidos pelo chamador | `test_volta_selada_reconferida_nao_e_sucessora_de_si` (módulo `test_brief_volta_selada`) | sha None: o próprio não sai (falha fechada) | passou; M3 morreu |
| review A3 (v048): selado no teto de 1 MiB é lido, acima conta sem prova | `SeladoSemProva.test_selado_no_teto_e_lido` | exatamente 1 MiB (`<=`) | passou; M2 morreu |
| Compatibilidade da assinatura nova | `ProprioPelosBytesConferidos` (2 testes, agora com identidade e sha do chamador) | n/a | passou |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 543de6cf96bd54b537a7b9b1bf1b4dd55e5b7956 --modulos test_volta_conta_pelo_historico`, rc=0, `base=543de6cf96bd head=f619e4347915`): `ProprioPelosBytesConferidos.test_a_mao_conferido_com_o_selado_no_disco_conta` e `test_selado_conferido_segue_fora_da_contagem` saem `H=ok · B=erro · prova (exceção)` (a assinatura nova); contagem `não prova (passa na base)=19; prova (exceção)=2`. Os 3 testes AT1 a AT3 saem `B=ok · não prova (passa na base)`: é o desenho declarado no modelo de ameaças (guardas que a base e o conserto devem passar, para o conserto não reabrir o furo). A prova deles é a mutação.

Mutantes (`bin/forge-mutante tests/mutantes/v049-i231-volta-bytes-conferidos.json`, rev=f619e4347915, rc=0): `M1 · morreu · bin/forge-check:5385`, `M2 · morreu · bin/forge-check:5379`, `M3 · morreu · bin/forge-check:10288`. `--cobertura --base 543de6cf` (rc=0): as duas linhas de guarda do diff (5379, 5385) saem `coberta`; as 5 specs v048/v0480 editadas só reapontam o trecho `de`, e conferi à mão que cada `de` ocorre uma única vez em `bin/forge-check` (não rodei essas 5 specs: ordem do dono de 04/12, só a spec do pedido).

Leitura do diff: a identidade `(st_dev, st_ino)` sai do mesmo descritor da leitura (`ler_com_identidade`, `voltas_da_branch`, `regravar_brief` devolve a do temporário que o `os.replace` leva ao nome); os 3 chamadores (`brief conferir`, `brief mensagem`, `brief selar`) passam a identidade, e `conferir_volta` sem ela falha fechada. O sha vem de `hashlib.sha256(conteudo)`, não do `texto` recodificado. Sem bug achado. Suíte inteira não rodada (CI); só o módulo afetado, o vermelho e os mutantes.

Nota de ambiente (fora do diff): `bin/forge-testes --vermelho` lançado em segundo plano com `&` no mesmo comando saiu sem rodar no clone certo (a 1.ª tentativa mediu outra árvore, descartada); rodei de novo com `cd` no próprio comando em segundo plano.
