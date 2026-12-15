---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-escrita-citada
commit: b2d73441fd954b0c2a6791410b25f073cdbd7f48
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 selo-escrita-citada (PR 1536, E1.2415, revalidação da volta E1.2413)

- ci: b2d73441fd954b0c2a6791410b25f073cdbd7f48 verde
CI do head lido com `gh pr checks 1536` (run 49652082001, headSha b2d73441): suíte 1/10 a 10/10, pareceres, passos, python 3.14, instalação, teto de pulados, mutação (lista e as 3 specs do diff com job) e a conferência da catraca, tudo pass; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam o parecer e o rótulo.

## O que mudou (`forge-check parecer delta`, 2a068b9f..b2d73441)
No domínio do QA: `bin/forge-check` (`citacoes_do_brief_de_volta` agora só devolve a sonda, só com `Volta-de:` e `--ref`, chamada em `avaliar_brief`; o achado sai só pareado por `achados_do_pedido`), `tests/test_brief_sonda_escrita.py`, `tests/test_brief_ej34_sonda.py`, as specs `v049-selo-escrita-citada.json`, `v048-brief-achado-escrita.json`, `v0481-brief-sonda-escrita.json` e o fragmento do changelog. Sem bug: a escrita só deixa de barrar o que a volta pareia com o parecer lido da `--ref`; sem `--ref` ou sem `Volta-de:` tudo segue conferido como escrita.

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Decisão do dono 15/12 16:32 (opção A) com a correção de segurança A1/A2: as linhas reais S1, S2, A1 do brief 1232 não barram a escrita quando a `--ref` tem os pareceres | `CitacaoDoPR1533.test_linhas_citadas_do_brief_1232_com_ref_nao_barram_a_escrita` | `--ref` com parecer pareado | passou (CI e local) |
| Sem `--ref` as mesmas linhas seguem barradas (S3) | `test_linhas_citadas_do_brief_1232_sem_ref_seguem_barradas`, `SondaComCaminhoDeHook.test_sem_ref_ou_sem_volta_de_a_entrada_segue_barrada` | sem `--ref`, sem `Volta-de:` | passou; cai no 2a068b9f (`prova (asserção)`) |
| Marca inventada (S1: A99; S2: parecer inexistente; S9 sonda) segue barrada ou recusada pela volta | `EscritaForjadaNaVolta.test_achado_com_marca_inventada_segue_barrado`, `test_sonda_inventada_sem_ref_segue_barrada`, `test_sonda_inventada_com_ref_e_recusada_pela_volta` | com e sem `--ref` | passou; os dois primeiros caem no 2a068b9f, o terceiro é guarda (passa nos dois) |
| O achado só sai pareado: texto alterado, outro pedido, parecer com problema, sem `--ref`/`Volta-de:`, decisão com caminho seguem barrados | `AchadoComCaminhoDeHook` (4 testes `segue_barrado`), `RecomendadoComCaminhoDeBriefs.test_recomendado_com_texto_alterado_ou_caminho_na_decisao_segue_barrado` | texto, pedido, parecer inválido, decisão | passou; os quatro primeiros e o recomendado caem no 2a068b9f |
| API: `citacoes_do_brief_de_volta(texto, secoes, ref)` só tira a sonda, e só com `--ref` e `Volta-de:` | `test_citacoes_do_brief_de_volta_tiram_so_a_sonda_com_ref` | sonda/achado/linha comum × com e sem `Volta-de:`/`--ref` | passou; cai no 2a068b9f (exceção de assinatura) |
| A volta segue recusando sonda sem par, de outro pedido ou com problema; `- arquivos:`, linha comum e sonda sem sha seguem barradas | `SondaComCaminhoDeHook` (5 testes), `test_arquivos_ou_linha_comum_com_pasta_de_parecer_segue_barrada` | `rc=1` com `volta:` | passou (guardas; passam nos dois heads) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 2a068b9fd84ed0b8464e346517b786d7426f0a16 --modulos test_brief_sonda_escrita,test_brief_ej34_sonda`, rc=0:
`vermelho: base=2a068b9fd84e head=b2d73441fd95 módulos=test_brief_sonda_escrita,test_brief_ej34_sonda (restrito por --modulos)`; `revertidos à base: bin/forge-check, changelog.d/v049-selo-escrita-citada.md, docs/qa/..., docs/reviews/..., docs/security/...`; `contagem: não prova (passa na base)=26; prova (asserção)=9; prova (exceção)=1`. `EscritaForjadaNaVolta.test_achado_com_marca_inventada_segue_barrado` e `test_sonda_inventada_sem_ref_segue_barrada` voltam `H=ok · B=falha`: a escrita forjada da volta caiu antes e agora passa. Contra a base do pedido (92464bcc, `--vermelho`, rc=0): `não prova=32; prova (API ausente)=1; prova (asserção)=3`: os testes de comportamento da base (barrado sem `Volta-de:`/`--ref`) são guardas que passam também na base, como esperado para um afrouxamento.

## Mutantes
`bin/forge-mutante tests/mutantes/v049-selo-escrita-citada.json --processos 2` no rev b2d73441fd95 (spec eee07676…): `M1 morreu · bin/forge-check:10368`, `M2 morreu · :10368`, `M3 morreu · :10370`, `M4 morreu · :10907`, rc=0. `--cobertura --base 92464bcc`: as condições das linhas 10368 e 10370 estão `coberta` por M1 a M3; a linha 10907 é a atribuição `sondas | citadas`, coberta por M4 (não é condição). Specs antigas editadas: `v0481-brief-sonda-escrita.json` e `-2.json` e a do pedido: job de CI `mutação (specs do diff)` pass no head. A `v048-brief-achado-escrita.json` não tem job de CI e o `forge-mutante` recusou por carga na minha janela (`load1/nproc 1.00 no teto 0.75 ... Nada foi executado`, rc=2, três tentativas); apliquei à mão, numa cópia em `$TMPDIR` com o controle verde (6 testes `AchadoComCaminhoDeHook` OK), os 6 mutantes `de`→`para` da spec e rodei os testes nomeados: M1 a M6 todos caem, nenhum sobrevive. O nome dos testes renomeados na spec confere com os existentes no módulo.

Janela de carga: `cpu.pressure` não existe no cgroup; `cpu.stat` no início da rodada `usage_usec 305727157218`, `throttled_usec 40891077609`; no fim `usage_usec 306369772331`, `throttled_usec 40897675294` (acumulado do cgroup).

Suíte inteira: não rodada, vale o CI do head. Sem achado.
