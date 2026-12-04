---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-espera-404
commit: b5fa5f2246a10b4b3b4d07a5b91fd46bbecba72a
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-espera-404 (PR 1178, E1.192)

- ci: b5fa5f2246a10b4b3b4d07a5b91fd46bbecba72a verde

## Achados
- A1 (bloqueante) skills/esperar-estado/SKILL.md:22 · o reset `*) sem=0;;` (requisito "4 voltas seguidas") não tem teste: removido nos dois laços (SKILL.md e envio-longo.md:43), `tests.test_esperar_estado.LacoDoPr` passa 8/8. Falta caso que alterne sem-checks, pendente, sem-checks.
- A2 (recomendado) .github/workflows/espera.yml:78 · a leitura dos statuses usa `ler`, mas nenhum teste ou mutante cobre o 404 nela: trocar `ler` por chamada direta da API deixa `test_espera_amarela` 20/20 verde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 404 transitório da abertura tem nova tentativa (3 leituras, 5 s) | `EsperaRoda.test_404_transitorio_na_leitura_dos_jobs_vira_nova_tentativa_e_nao_vermelho` | 2 falhas e a 3ª lê | passou |
| 404 que persiste é vermelho, sem gravar | `EsperaRoda.test_404_que_persiste_e_vermelho_depois_de_3_leituras_e_nunca_grava` | teto de 3 leituras | passou |
| outro erro da API não tem nova tentativa | `EsperaRoda.test_erro_que_nao_e_404_nao_tem_nova_tentativa` | falha fechada | passou |
| só a repetição declarada (for 1 2 3, sleep 5) | `EsperaRoda.test_nenhum_job_fica_em_laco_de_espera` | sem laço de espera | passou |
| opened sem rodada: 4 voltas seguidas saem com fim=sem-ci (curto e longo) | `LacoDoPr.test_pr_recem_aberto_sem_checks_espera_e_sem_rodada_sai_com_sem_ci` | 4 voltas; MERGED na 3ª; erro de outro texto | passou |
| "seguidas": a sequência interrompida zera o contador | nenhum | contador consecutivo | sem teste (A1) |
| pendente de verdade não vira sem-ci | `LacoDoPr.test_checks_pendentes_de_verdade_nao_viram_sem_ci` | teto | passou |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_espera_amarela,test_esperar_estado`, carga 5,1):

```
vermelho: base=829e6f418125 head=b5fa5f2246a1 módulos=test_espera_amarela,test_esperar_estado (restrito por --modulos)
test_404_que_persiste_e_vermelho_depois_de_3_leituras_e_nunca_grava · H=ok · B=falha · prova (asserção)
test_404_transitorio_na_leitura_dos_jobs_vira_nova_tentativa_e_nao_vermelho · H=ok · B=falha · prova (asserção)
test_nenhum_job_fica_em_laco_de_espera · H=ok · B=falha · prova (asserção)
test_pr_recem_aberto_sem_checks_espera_e_sem_rodada_sai_com_sem_ci · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=33; prova (asserção)=3; prova (exceção)=1
```

`test_erro_que_nao_e_404_nao_tem_nova_tentativa` e `test_checks_pendentes_de_verdade_nao_viram_sem_ci` passam na base: são guardas de não regressão, sem prova de vermelho (esperado).

Mutantes declarados (`bin/forge-mutante tests/mutantes/v049-espera-404.json`, rc=0): M1 a M6 morreram. A lista cobre as linhas de guarda do diff, menos as duas de A1 e A2.

Mutantes meus, à mão, sobreviventes (árvore restaurada com `git checkout`): sem o reset `*) sem=0;;` nos dois laços, `LacoDoPr` 8/8 verde (A1); statuses sem `ler`, `test_espera_amarela` 20/20 verde (A2).

CI do head: todos os checks verdes fora `catraca` e `catraca (conferência)` (esperam o rótulo `afrouxa-regra`) e `bateria`, que esperam parecer; suíte em 10 partes, python 3.14, instalação e teto de pulados verdes. Suíte inteira não rodada aqui (ordem do dono).

Observação: a nota "sem rodada em 2 min" da tabela do SKILL.md vale 90 s (a 4ª volta sai antes do sleep).
