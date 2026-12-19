---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-conferir-rede-doc
commit: 6065dfc3ee6ec42cccbe71d697a39256173f8a09
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-pesos-conferir-rede-doc (PESOS-CONFERIR-REDE-DOC, E1.2845), 1ª rodada

- ci: 6065dfc3ee6ec42cccbe71d697a39256173f8a09 verde
CI lido no `gh pr checks 1592`: todos os checks do head verdes (suíte 10 partes, mutação das specs do diff, instalação, catraca conferência); só `bateria (espera parecer)` pendente, que espera este parecer.

afrouxamento real: não. O diff só acrescenta: o `--conferir` passa a imprimir os motivos de chave antes de ler a API, e a skill ganha a frase "exige rede e `GH_TOKEN`". Nenhuma regra, invariante ou guarda foi removida ou estreitada.

Diff inteiro contra a develop (base 573b5309): `scripts/pesos-do-ci.py`, `tests/test_pesos_do_ci.py`, `tests/mutantes/v049-pesos-conferir-rede-doc.json`, `skills/trabalho-em-paralelo/ritmo-e-corte.md`, `changelog.d/`.

## Critério → teste → resultado
Sem especificação de UX; as obrigações vêm do pedido e do cartão PESOS-CONFERIR-REDE-DOC.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com a API fora, o `--conferir` mostra a chave fantasma antes do erro e sai 1 | `DepoisDoF6.test_conferir_com_a_api_fora_mostra_a_chave_fantasma_antes_do_erro` | API que levanta exceção; chave fantasma; rc 1 | passou |
| O erro da API continua sem detalhe nem token | `Principal.test_erro_da_api_sai_sem_detalhe_e_sem_o_token` | mensagem só com a classe da exceção | passou |
| Pesos em dia saem 0, velhos saem 1, peso fora do medido nomeia o módulo | `DepoisDoF6.test_conferir_*` (5 testes existentes) | arquivo que não é objeto; peso não numérico; fator e piso | passou |
| A skill diz que o `--conferir` exige rede e `GH_TOKEN` | leitura do diff em `ritmo-e-corte.md` | n/a | passou |

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 573b5309bf609df96253ee48d3a51d433d27eb36 --modulos test_pesos_do_ci`

```
vermelho: base=573b5309bf60 head=6065dfc3ee6e módulos=test_pesos_do_ci (restrito por --modulos)
tests.test_pesos_do_ci.DepoisDoF6.test_conferir_com_a_api_fora_mostra_a_chave_fantasma_antes_do_erro · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=33; prova (asserção)=1
```
O único teste novo prova. Os 33 restantes já existiam e passam no head (módulo inteiro: 34 testes OK).

## Mutação
Spec `tests/mutantes/v049-pesos-conferir-rede-doc.json`: 1 mutante (tira a chamada `acusar(motivos)` antes da API). A guarda mudada no diff é uma só, a ordem da acusação; `bin/forge-mutante --cobertura --base 573b5309...` não listou condição sem mutante.
- `bin/forge-mutante` local não rodou: o semáforo da máquina recusou (`load1/nproc 1.00` acima do teto 0.75), nada executado. Não conta como veredito.
- Substituto à mão, em cópia de `git archive` em `$TMPDIR`: com a linha removida o teste novo falha (`'test_fantasma' not found in 'pesos-do-ci: erro ao ler a API (OSError)'`) e o módulo inteiro cai com 2 falhas. O mutante morre.
- O check do CI `mutação (specs do diff) (tests/mutantes/v049-pesos-conferir-rede-doc.json)` está verde no head.

## Bordas conferidas
- Arquivo de pesos que não é objeto: acusa "arquivo não é um objeto", não lê a API, sai 1 (comportamento anterior preservado, teste existente).
- Sem duplicar saída: motivos de chave saem uma vez antes da API; os de tempo saem depois, separados em `fora`. Sem motivo repetido.
- Erro da API: o `except` genérico continua sem detalhe, sem vazar o token.
