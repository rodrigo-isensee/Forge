---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hist-parecer-sha-nao-commit
commit: b502e2d450ea95535629ba14ad50c912bf3cc2c8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 HIST-PARECER-SHA-NAO-COMMIT (PR 1589, 1.ª rodada)

- ci: b502e2d450ea95535629ba14ad50c912bf3cc2c8 verde
Lido do `gh pr checks 1589` no head: tudo verde (suíte 1 a 10, mutação das 6 specs do diff, pareceres, passos, instalação) fora `bateria`, `catraca (espera rótulo)` e `catraca` (a `catraca` falhou só em "Conferência verde", que espera o parecer).

afrouxamento real: não. A leitura só pula a linha `parecer conferido X` com correção posterior que vincule X como blob de um arquivo do diff de C; sem isso a falha fechada segue (A1 a A8 provados). As 3 specs antigas editadas (revisor-wt-e6a-1, e6a-3-2, v0479-trilha-forge-check-3) só realinham o trecho `de`/`para` ao código movido para `conferidos_do_historico`, mesma mutação, e passam no CI.

## Critério → teste → resultado
Escopo: sem `CA-n` (conserto de controle); a obrigação é o modelo de ameaças `docs/security/ameacas/v049-hist-parecer-sha-nao-commit.md` (A1 a A8, A13, A14, corpus legítimo). A9 a A12 (hook e `anotar`) ficam fora deste PR (PR-1 é só a leitura, conforme o cabeçalho do teste); A15 é cartão próprio.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Corpus legítimo (correção real, 8 e 40 caracteres) | test_corpus_a_correcao_real_tira_o_blob_e_poe_o_commit | h de 8 e de 40 | passou |
| Sem correção: falha fechada e mensagem blob/ausente/sem pai | test_sem_correcao_segue_ilegivel_e_diz_que_nao_e_commit | blob, ausente, commit raiz | passou |
| A1 ausente nunca pulado; gitlink e apagado não vinculam | test_a1_commit_ausente..., test_a1_gitlink_ou_apagado... | sha falso, 160000, zeros | passou |
| A2 commit legível nunca sai, nem posto como blob | test_a2_commit_legivel_nunca_sai... | commit como entrada 100644 | passou |
| A3 blob de outro arquivo ou de outra rodada | test_a3_blob_de_outro_arquivo_ou_de_outra_rodada_nao_vincula | outro arquivo, outra rodada | passou |
| A4 texto do PR não decide | test_a4_o_texto_do_pr_nao_decide | PR 9999 | passou |
| A5 prefixo 6, maiúsculo, outro sha, ambíguo | test_a5_prefixo_curto... | 6, 7/8, maiúsculo | passou |
| A6 correção anterior ou fora do Histórico | test_a6_correcao_antes... | posição, seção | passou |
| A7 correção na posição da linha (reprovado mais novo vence) | test_a7_a_correcao_vale_na_posicao... | conferido entre X e a correção | passou |
| A8 dois shas ou duas marcas | test_a8_dois_shas_ou_duas_marcas... | 2 e 2 | passou |
| A13 custo do git | test_a13_chamadas_do_git_crescem_com_as_linhas | 200 linhas, 20 ilegíveis | passou |
| A14 leitor único e os dois leitores iguais | test_a14_um_so_leitor... | PARECER_CONFERIDO só na definição e na função | passou |
| `pr` e volta honram a correção e sem ela falham | PrEVolta (2 testes) | rc≠0 sem correção | passou |

Lacunas da matriz, sem bloqueio: tree e tag anotada como X não têm teste próprio (caem no mesmo ramo `não é commit (<tipo>)`, vínculo por blob os exclui); C merge e crases no sha não têm teste dedicado (crase não casa `PARECER_CONFERIDO`, a linha não é lida, comportamento de hoje); tamanho de 880 linhas coberto por A13 em escala menor.

## Provas
- Testes do módulo: `python3 -m unittest tests.test_hist_parecer_sha_nao_commit` → `Ran 15 tests ... OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho 573b5309bf609df96253ee48d3a51d433d27eb36 --modulos test_hist_parecer_sha_nao_commit` → `vermelho: base=573b5309bf60 head=b502e2d450ea ...`, 15 testes `H=ok · B=erro · prova (API ausente)`, `contagem: prova (API ausente)=15`. Observação: a base erra por falta de `NOMES_DO_CONFERIDO`/`motivo_do_ilegivel` (o `setUp` chama a API nova), então o vermelho é de API ausente e não por asserção; a asserção de comportamento é provada pelos mutantes abaixo.
- Mutantes: `bin/forge-mutante` das 3 specs `tests/mutantes/v049-hist-parecer-sha-nao-commit*.json` numa rodada (`--processos 2`): os 18 mutantes `morreu`, de `bin/forge-check:2974` a `:3034` (4 por erro do teste declarado com o controle verde); rc=0, nenhum sobrevivente.
- `bin/forge-mutante --cobertura --base 573b5309bf609df96253ee48d3a51d433d27eb36` (`base=573b5309bf609df96253ee48d3a51d433d27eb36 mb=573b5309bf609df96253ee48d3a51d433d27eb36 rev=b502e2d450ea95535629ba14ad50c912bf3cc2c8`): nenhuma condição sem mutante; as linhas 2974 e 2998 (leitor único) isentas pela spec do leitor único; 3 specs antigas marcadas `spec editada`.
- Janela de carga: n/a (sem E2E nem velocidade); o `forge-mutante` recusou algumas vezes por load1/nproc 1.00 acima do teto 0.75 e rodou quando baixou.
