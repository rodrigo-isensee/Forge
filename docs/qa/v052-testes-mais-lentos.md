---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-mais-lentos
commit: d2751abbadab9b4e82856b81b0e71f0014df7252
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, testes mais lentos (PR 2046, E900.1452)

- ci: d2751abbadab9b4e82856b81b0e71f0014df7252 verde
Lido em `gh pr checks 2046`: partes 1 a 10, `bateria`, `catraca` e mutação verdes; só o status `bateria (suíte verde, falta parecer)` pendente.

afrouxamento real: não. O PR muda só testes, documento e changelog; os três auxiliares passam os mesmos argumentos, ambiente e `-I` ao mesmo `bin/forge-check`, e as chamadas diretas que já existiam continuam. A única diferença é ler o bytecode em `bin/__pycache__/` (ver S3 e S6).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 os três auxiliares usam o lançador | `test_os_auxiliares_usam_o_lancador` e vermelho contra a base | com e sem `-I` | passou |
| CA-2 o lançador com `-I` é o mesmo programa | `test_o_isolado_e_o_mesmo_programa_que_o_python_menos_i` e mutação das guardas | cópia de teste roda direto | passou |
| CA-3 sem tirar cobertura | 31 mutantes de cinco specs antigas, todos mortos | guardas do `forge-check` e do módulo de pareceres | passou |
| CA-4 mudança no script é vista na chamada seguinte | sonda S1 a S3 | mesmo tamanho e mesmo segundo | passou na cópia de teste; limite em S3 |
| CA-5 ganho no servidor | anotações `forge-tempos` e tempo por job | ruído entre rodadas | há ganho nos módulos; sem ganho no pior job |

## Sondas
- S1 · cópia do script, mudada entre duas chamadas por `comando_do_forge_check` · espera: a 2a vê a mudança · obtido: viu, com e sem -I, nos três casos (tamanho, segundo, nenhum dos dois)
- S2 · lançador direto, mudança de tamanho ou de segundo · espera: a 2a vê · obtido: viu, com e sem -I
- S3 · lançador direto, mesmo tamanho e mesmo segundo · espera: a 2a vê · obtido: não viu (compilado anterior); só alcançaria teste que reescrevesse o script do repositório, e os três módulos só o leem
- S4 · condição do -I invertida, em spec temporária do QA · espera: teste cai · obtido: caiu
- S5 · todo filho com -I, em spec temporária do QA · espera: teste cai · obtido: caiu
- S6 · mutante no `forge-check` chamado pelo lançador, inclusive sob -I · espera: morre · obtido: morreu (a ferramenta dá data única a cada escrita)

## Ganho no servidor
Fonte: anotações `forge-tempos` pela API das rodadas 52959679379 (base) e 52984781999 (este PR, mesmo head). Limite: a rodada 52972915577 não devolveu anotações pela API e o log pede host fora da lista liberada, que não foi liberado; dela valem só os tempos por job. Há uma amostra de cada lado, em bases diferentes.

A soma das 665 unidades comuns caiu para 0,906 da base; o "descontado" abaixo tira essa diferença de máquina.

| Módulo (s) | Base | PR | Diferença | Descontado |
|---|---|---|---|---|
| `test_volta_por_delta` | 188,5 | 146,7 | -41,8 | -24 |
| `test_selo_e_entrega` (17 unidades) | 450,1 | 313,6 | -136,5 | -94 |
| `test_etapa_do_brief` | 85,2 | 48,7 | -36,5 | -28 |
| Soma dos três | 723,8 | 509,0 | -214,8 | -147 |
| `test_conferencia_dois_pedidos` (herda o auxiliar) | 205,8 | 167,4 | -38,4 | -19 |

O ruído é grande: módulos fora do diff variaram mais (`test_voltas` 26,9 para 49,3).

| Jobs das partes (s) | 52959679379 | 52972915577 | PR |
|---|---|---|---|
| Soma das 10 | 4590 | 4731 | 4381 |
| Maior | 659 | 634 | 682 |

A soma caiu 209 s e 350 s; o maior job (parte 1) não caiu, então a rodada não termina antes por este PR.

## Vermelho antes do verde
`bin/forge-testes --vermelho 697fbeb84ac138cbd9b40a3b7877df6bd045f14e --modulos test_suite_partes`, rc=0:

```
vermelho: base=697fbeb84ac1 head=d2751abbadab módulos=test_suite_partes (restrito por --modulos)
revertidos à base: changelog.d/v052-testes-mais-lentos.md, docs/engineering/testes-mais-lentos.md, tests/apoio_forge_check_rapido.py
tests.test_suite_partes.ForgeCheckSemRecompilarNosModulosLentos.test_o_isolado_e_o_mesmo_programa_que_o_python_menos_i · H=ok · B=erro · prova (exceção)
tests.test_suite_partes.ForgeCheckSemRecompilarNosModulosLentos.test_os_auxiliares_usam_o_lancador · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=80; prova (exceção)=2
```

## Mutação
Spec do PR, `bin/forge-mutante tests/mutantes/v052-testes-mais-lentos.json` (IDs omitidos):

```
forge-mutante: pedido=v052 rev=d2751abbadab spec=30a014bc4689f5c04e11cc852d836dd41acf1ea4e9a72e5c5a82c69a4a0c03ed
morreu · tests/apoio_forge_check_rapido.py:21
morreu · tests/apoio_forge_check_rapido.py:31
morreu · tests/apoio_forge_check_rapido.py:32
```

`--cobertura --base 697fbeb84ac138cbd9b40a3b7877df6bd045f14e` aponta a linha 31 como "sem mutante" porque a troca declarada sai do nó da condição. Não é achado: é apoio de teste, não controle, e a condição morreu nas sondas S4 e S5.

Specs antigas com o lançador novo (cópias descartáveis da ferramenta, 31 linhas "morreu", rc=0): `maq-i5-prova-bateria`, `mp1311-conferencia-janela`, `conferente-c2c3`, `v052-entrega-endereco-da-copia-2` e `v0457-aqr2`. É amostra: 83 specs citam os três módulos.
