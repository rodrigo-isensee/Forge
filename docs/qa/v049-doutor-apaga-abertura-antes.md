---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-doutor-apaga-abertura-antes
commit: db32d9a0252f062da345144c63d5121006a02dbc
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (PR 1708, registro `abertura` anulado antes da trava)

Etapa E1.3761, revalidação. Delta lido e testado: de 04a754058 a db32d9a02 (`hooks/doutor.py`, `tests/test_doutor.py`, quatro specs de mutantes e o fragmento do changelog). Os commits acima de db32d9a02 são só pareceres.

- ci: db32d9a0252f062da345144c63d5121006a02dbc verde
run 51542033269: suíte, instalação e mutação das quatro specs verdes; `bateria (pareceres)` e `bateria` vermelhas pela falta dos pareceres deste commit. Catraca verde no run 51542102528.

## A1 da rodada anterior: fechado
`test_falha_so_no_registro_de_abertura_nao_derruba_o_diagnostico` faz falhar só o `gravar_abertura`, pelo hook de verdade, e exige rc 0, o erro no erros.log e o cache `doutor` com a data do dia. O mutante que estreita o tipo dessa captura, em `tests/mutantes/v049-doutor-apaga-abertura-antes-2.json`, morreu no CI por falha do teste.

## Respostas ao brief
- **Os mutantes novos morrem no CI pelo teste certo?** Sim. Cada um dos três declara um só teste, o da sua guarda, e os três morreram por falha, sem a marca `(erro)`.
- **Trocar os dois lugares juntos ainda prova cada guarda?** A troca dupla prova que alguma anulação acontece antes da trava; sozinha, não separa as duas, porque uma cobre a outra pelo hook inteiro. Cada uma é separada por outro caso:
  - a do `principal`: o mutante que a leva para depois dos caminhos da sessão (`hooks/doutor.py:448`), na spec `-2`;
  - a do `gravar_abertura`: os testes que chamam a função direto e olham o registro no pedido da trava, e o mutante declarado que a leva para depois do import (`hooks/doutor.py:381`).
  - Levar só a do `gravar_abertura` para dentro da trava não tem mutante declarado. A linha não mudou neste delta, e por leitura `test_registro_que_e_link_perde_so_o_nome_antes_da_trava` cairia. A minha sonda dessa separação não rodou (abaixo).
- **Há afrouxamento real?**

afrouxamento real: não. O registro velho deixa de valer em mais casos, os leitores não mudaram e os testes anteriores seguem com as mesmas asserções.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 a CA-9 da rodada anterior | `RegistroDeAbertura` e `AberturaPeloHook` | as da rodada anterior | passou |
| CA-10 pasta de estado que falha ao ser resolvida | `test_pasta_de_estado_que_falha_ao_ser_resolvida_nao_segura_o_registro_velho` | arquivo acessório quebrado | passou |
| CA-11 erro antes da gravação da abertura | `test_erro_nos_caminhos_da_sessao_nao_segura_o_registro_velho` | arquivo de ambiente que é pasta | passou |
| CA-12 falha só no registro não derruba o diagnóstico | `test_falha_so_no_registro_de_abertura_nao_derruba_o_diagnostico` | falha isolada da gravação | passou |

## Cenários e resultado real

### Testes afetados
`python3 -m unittest tests.test_doutor.RegistroDeAbertura tests.test_doutor.AberturaPeloHook tests.test_forge_check_sessao_em_curso`: 58 testes, OK.

### Vermelho (`bin/forge-testes --vermelho 04a75405862376cdca42c15fe19f96a5d1022d48 --modulos test_doutor`, rc 0)
```
vermelho: base=04a754058623 head=1ba54cf6d222 módulos=test_doutor (restrito por --modulos)
tests.test_doutor.AberturaPeloHook.test_erro_nos_caminhos_da_sessao_nao_segura_o_registro_velho · H=ok · B=erro · prova (exceção)
tests.test_doutor.AberturaPeloHook.test_pasta_de_estado_que_falha_ao_ser_resolvida_nao_segura_o_registro_velho · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=170; prova (asserção)=1; prova (exceção)=1
```
O terceiro teste novo passa no código anterior, como o autor disse: a captura já existia lá. Quem o prova é o mutante do tipo.

O `B=erro` do teste dos caminhos depende da carga da máquina. No código anterior, o registro do erro roda sob um prazo de 0,5 s e, com a CPU estrangulada, o erros.log não sai, então o teste cai ao lê-lo. Em cópias em que o log saiu (10 execuções), o mesmo teste caiu por asserção: o registro velho fica. Nos dois casos ele cai no código anterior. No head passou em todas as execuções.

### Mutação
`bin/forge-mutante --cobertura --base 04a75405862376cdca42c15fe19f96a5d1022d48`: rc 0 (`base=04a75405862376cdca42c15fe19f96a5d1022d48 mb=04a75405862376cdca42c15fe19f96a5d1022d48`).

No CI deste commit (`base=f67f69b2170c86b29af6663d409a55ce5309e1c5`), sem sobrevivente nem "sem veredito":

| Spec em `tests/mutantes/` | Resultado |
|---|---|
| `v049-doutor-apaga-abertura-antes.json` | 7 de 7 morreram (dois por erro do teste declarado, que passa sem o mutante) |
| `v049-doutor-apaga-abertura-antes-2.json` | 3 de 3 morreram por falha |
| `v049-versao-abertura-registro.json` | 8 de 8 morreram |
| `v049-versao-abertura-registro-3.json` | 1 de 1 morreu |

O tipo do `except` novo sem mutante já está registrado pela segurança e não se repete aqui.

## O que não foi verificado
Mutação local: três tentativas recusadas pelo semáforo da máquina (CPU estrangulada no cgroup, nada executado). Acessibilidade e E2E: não se aplicam.
