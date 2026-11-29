---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-jarvis-md
commit: 9bd5888fbaecef1e6ebdc982929ab59e2205eee3
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 faixa agents/jarvis.md (E14.345, PR 1010, 1ª rodada)

## Achados
- A1 (bloqueante) docs/melhoria/faixa-jarvis-md.md:12 · o texto citado de `docs/regras/R-SEGURANCA.md` copia a frase da regra: `test_forge.AntiDuplicacao.test_regra_so_na_fonte` cai (cite o ID). Reproduzido local e no CI; troque a citação pelo ID R-SEGURANCA e a linha.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Decisão C (28/11 11:47): passo 6 diz que o não explorável sem outra volta vira cartão | `test_jarvis_nucleo.VoltaRetomadaEAceiteEmParalelo.test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona` | texto exato do passo 6 | passou (cai na base) |
| Sai "os três portões numa volta única" do jarvis.md, segue no tech-lead e nos invariantes | `test_jarvis_nucleo` inteiro (46 testes), invariantes em `tests/config.json:379` | teto do núcleo; invariante do tech-lead | passou |
| Doc da faixa sem copiar texto de regra | `test_forge.AntiDuplicacao.test_regra_so_na_fonte` | regra só na fonte | FALHOU (A1) |

## Cenários e resultado real
Vermelho antes do verde, `bin/forge-testes --vermelho 31ddb406955a61308387028d16428a9efb4d2e76 --modulos test_jarvis_nucleo`:
`tests.test_jarvis_nucleo.VoltaRetomadaEAceiteEmParalelo.test_o_recomendado_de_seguranca_nao_exploravel_so_pega_carona · H=ok · B=falha · prova (asserção)`
`contagem: não prova (passa na base)=45; prova (asserção)=1`

Local: `python3 -m unittest tests.test_jarvis_nucleo` = 46 testes OK.

CI do head 9bd5888f no PR 1010 (`gh pr checks`): verde em bateria (passos), bateria (python 3.14), bateria (verificações longas), instalação, catraca, suíte partes 2, 4 e 5; vermelho em suíte (python 3.12, parte 3/5) pelo A1 (job 141323994794); parte 1/5 ainda rodava na leitura. Sem a linha de CI verde, por haver check vermelho.

Observação, sem achado: `skills/briefs-e-conferencia/autor-ate-o-merge.md` e `docs/regras/R-SEGURANCA.md:17` seguem com a regra antiga; o doc da faixa os declara fora de escopo.
