---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-escrita-citada
commit: 2a068b9fd84ed0b8464e346517b786d7426f0a16
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 selo-escrita-citada (PR 1536, E1.2407)

- ci: 2a068b9fd84ed0b8464e346517b786d7426f0a16 verde
CI do head lido com `gh pr checks 1536`: suíte 1/10 a 10/10, pareceres, passos, instalação, teto de pulados, mutação (lista e as 4 specs do diff) e a conferência da catraca, tudo pass; só `catraca` (espera o rótulo) fora.

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Decisão do dono 15/12 16:32 (opção A): as linhas reais S1, S2 (sonda) e A1 (achado) do brief 1232, sem o parecer relido, não barram a escrita | `CitacaoDoPR1533.test_linhas_citadas_do_brief_1232_nao_barram_a_escrita` | sem `--ref`, parecer de outro repositório | passou; cai na base (`H=ok · B=falha`) |
| Só o texto citado sai; a decisão do recomendado após o último ` · ` segue conferida | `test_citacoes_do_brief_de_volta_tiram_so_o_texto_citado`, `RecomendadoComCaminhoDeBriefs.test_caminho_na_decisao_segue_barrado` | com e sem separador, com e sem `Volta-de:` | passou; `B=erro (API ausente)` |
| Segue barrado: linha `- arquivos:`, linha comum do Entregar, sonda fora do formato (sem sha) | `test_arquivos_ou_linha_comum_com_pasta_de_parecer_segue_barrada` | os três casos em subTest | passou |
| Brief sem `Volta-de:` segue barrado (sonda e achado) | `test_sem_volta_de_a_entrada_segue_barrada`, `test_sem_volta_de_o_achado_segue_barrado` | ausência do cabeçalho | passou |
| A volta segue recusando sonda sem par, parecer de outro pedido ou com problema, ref ilegível (só a escrita deixou de barrar) | `..._segue_recusada_pela_volta` (4 testes), `test_sonda_alterada_ou_sem_par_no_parecer_e_recusada` | `rc=1` com mensagem `volta:` | passou |
| Achado já conferido pelo parecer sai inteiro, com separador no texto | `test_achado_conferido_com_separador_no_texto_sai_inteiro`, `test_achado_com_separador_sem_parecer_valido_mantem_o_fim` | separador ` · `, parecer válido e inválido | passou (guarda de regressão, passa na base; M4 a prova) |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 92464bcc7ec25e04f12fa0f110f086f86787ab8d --modulos test_brief_sonda_escrita,test_brief_ej34_sonda`, rc=0): `revertidos à base: bin/forge-check, changelog.d/v049-selo-escrita-citada.md`; `contagem: não prova (passa na base)=26; prova (API ausente)=1; prova (asserção)=10`. As linhas reais caem na base: `CitacaoDoPR1533.test_linhas_citadas_do_brief_1232_nao_barram_a_escrita · H=ok · B=falha · prova (asserção)`. Os 26 que passam na base são os de "segue barrado/recusado" (guardas que o afrouxamento não pode quebrar).

Mutantes (`bin/forge-mutante tests/mutantes/v049-selo-escrita-citada.json --processos 2`, rev=2a068b9fd84e): M1 a M7 `morreu`. `--cobertura --base 92464bcc`: as linhas 10368, 10372, 10374, 10376 estão `coberta` por M1 a M6; 10490 por M7; nenhuma condição sem mutante. As três specs antigas editadas: `v048-brief-achado-escrita.json` rodou, M1 a M6 `morreu`; `v0481-brief-sonda-escrita.json` e `-2.json` o `forge-mutante` recusou por carga (load1/nproc 1.00, teto 0.75, nada executado), valem os jobs de CI `mutação (specs do diff)` dessas duas, pass no head.

Janela de carga: cpu.pressure não existe no cgroup; `cpu.stat` no início da rodada `usage_usec 298758878646`, `throttled_usec` ao fim `40620540364` (`nr_throttled 417099`, acumulado do cgroup); `usage_usec` ao fim 299038492197.

Leitura do diff: `citacoes_do_brief_de_volta` só atua com `Volta-de:` e na escrita; o achado já conferido pelo parecer fica como estava. Sem bug.

Risco residual, é a própria decisão do dono (opção A) e não achado: no brief de volta sem `--ref`, uma linha com o formato de sonda ou de achado deixa de ser lida como escrita mesmo com texto alterado; a barreira passa a ser a conferência da volta com o parecer, que no repositório distinto não roda. O que vai a segurança.

Suíte inteira: não rodada, vale o CI do head.
