---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c2
commit: 58322a9a904a1b37c5a66a0355b5af936970996e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-mescla-automatica-c2 (E1.2725, PR 1585, revalidação da volta 1, só o delta)

afrouxamento real: não (a volta só acrescenta paradas ao `--disparo`: rascunho relido, rodada em qualquer status diferente de completed; nenhuma guarda sai e o caminho manual não muda).

Aprovado. O delta desde o parecer anterior (`forge-check parecer delta`: `bin/forge-fechar`, as duas specs de mutantes, `tests/test_fechar.py`, `tests/test_fechar_automatico.py`) fecha o A1 e o A2 e prova as paradas novas.

- ci: 58322a9a904a1b37c5a66a0355b5af936970996e verde

## Critério → teste → resultado (só o delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 (corpo ilegível no merge para) | `test_corpo_que_nao_se_rele_no_instante_do_merge_para` | falha de leitura do corpo (falha fechada) | passou; a guarda já existia, a prova é o mutante da linha 2623 (morreu) |
| A2 (título ilegível no merge para, frase própria) | `test_titulo_que_nao_se_rele_no_instante_do_merge_para` | falha de leitura do título | passou; mutante da linha 2620 morreu |
| CA6 (RB3): rodada em waiting, pending ou requested para | `test_rodada_em_outro_status_nao_concluido_no_instante_do_merge_para` | todo status diferente de completed | prova (cai na base) |
| RB3: PR que volta a rascunho antes do ready, o `--disparo` não o põe em pronto | `test_pr_que_volta_a_rascunho_antes_do_ready_para_sem_ready_nem_merge` | isDraft no 3c verdadeiro no passo 6; sem `gh pr ready` | prova (cai na base) |
| RB3: PR que volta a rascunho no instante do merge para | `test_pr_que_volta_a_rascunho_no_instante_do_merge_para` | isDraft relido | prova (cai na base) |

## Cenários e resultado real
- `bin/forge-testes --vermelho b855d9deab0fa9326f1d06d80171e2e6c3b40283 --modulos test_fechar_automatico`: `contagem: não prova (passa na base)=33; prova (asserção)=3`; nenhum cai no head. Os 3 que provam são os de status não concluído e as duas de rascunho; os testes de título e corpo passam na base porque as guardas já existiam, e a prova deles é o mutante.
- `bin/forge-mutante --base b855d9deab0fa9326f1d06d80171e2e6c3b40283` nas duas specs (`rev=58322a9a904a`, linha `base=b855d9deab0fa9326f1d06d80171e2e6c3b40283`): 19 mutantes, todos `morreu`, sem sobrevivente nem sem veredito (guardas em bin/forge-fechar:2608, 2616 a 2626, 2629, 2630, 2657, 2853 e 2870). Inclui a retirada do `|| die` do corpo (linha 2623) e do título (linha 2620), que antes sobreviviam.
- `bin/forge-mutante --cobertura --base b855d9deab0fa9326f1d06d80171e2e6c3b40283`: as linhas de guarda mudadas (2617, 2622, 2853) saem `coberta`, nenhuma sem mutante.
- CI: `gh pr checks 1585` no head 58322a9a904a: todos os jobs verdes (suíte 1/10 a 10/10, instalação, catraca e conferência, mutação das specs do diff, teto de pulados); só `bateria (espera parecer)` pendente, que espera o parecer. Os commits depois do head são só de parecer (review e segurança).
- Janela de carga (sem `cpu.pressure` no cgroup, uso o `cpu.stat`): usage_usec 148174315346 no início e 153067804639 no fim da sessão. A 1.ª tentativa dos mutantes recusou por carga da máquina (load1/nproc 1.00 acima de 0.75), sem executar; a segunda, com load 0.00, rodou.
- Sem tela, E2E nem rede real: acessibilidade não se aplica.
