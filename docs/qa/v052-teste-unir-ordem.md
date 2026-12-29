---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-unir-ordem
commit: 79b2695b5f9a39931b758e6e6e0ed5f0f0a34c93
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052, teste da união de blocos independe da ordem da pasta (PR 1916, E900.533)

Passada única sobre `9464fd2f4bad9b957eb3ab1fe9976024ccbbd4c2..79b2695b5f9a39931b758e6e6e0ed5f0f0a34c93`. O diff tem um teste (`tests/test_forge_copia_unir.py`) e um fragmento de changelog; nenhum código de produção.

- ci: 79b2695b5f9a39931b758e6e6e0ed5f0f0a34c93 verde

Lido com `gh pr checks 1916` nesse head: os checks concluídos passam ou estão pulados por serem de push; só `bateria (espera parecer)` está pendente, à espera deste parecer.

afrouxamento real: não. As asserções anteriores seguem iguais (as duas chamadas de `grande.bin` em cada fonte e as duas de `controle.txt`). O teste passou a exigi-las nas duas ordens de leitura, confere qual arquivo foi lido primeiro, e a falha simulada só termina na chamada de `controle.txt`, não na de qualquer arquivo. Nenhum hook, portão, catraca ou passo de CI muda.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesmo resultado em toda rodada | CT-01: teste do head com `os.listdir` natural, direta e contrária | ordem de leitura da pasta | passou nas três |
| O defeito existia antes | CT-02: o mesmo teste na base, mesmas três ordens | ordem de leitura da pasta | passou em natural e direta; caiu na contrária (`1 != 2`) |
| O teste ainda vigia o comportamento | CT-03 a CT-05: estragos em `bin/forge-copia` | união parcial, falha na base, segunda fonte | caiu nas duas ordens, nos três estragos |
| Sem regressão no módulo | CT-06: `python3 -B -m unittest tests.test_forge_copia_unir` | n/a | 70 testes, OK |

## Cenários e resultado real

Ambiente: Python 3.14.4, máquina carregada (load de 19 a 22). Os estragos e a comparação rodaram em cópias descartáveis extraídas por `git archive`, fora da cópia de revisão; nada deles foi commitado.

Ordens forçadas: um executor temporário troca `os.listdir` por `sorted(..., reverse=...)` antes de carregar o teste. Comando, por versão e ordem: `python3 -B ordem.py <cópia> <natural|direta|contraria> test_forge_copia_unir.DuasFontes.test_o_que_falhou_ou_uniu_so_o_comeco_na_base_vai_ao_principal`.

Base `9464fd2f4`, ordem contrária (o vermelho):

```
  File ".../antes/tests/test_forge_copia_unir.py", line 510
    self.assertEqual(sum(c[0] == "controle.txt" for c in self.nucleo.chamadas), 2)
AssertionError: 1 != 2
FAILED (failures=1)
```

Estragos em `bin/forge-copia` (o teste do head, um estrago por vez; cada saída traz as duas subrodadas):

| CT | Estrago | `ao_contrario=False` | `ao_contrario=True` |
|---|---|---|---|
| CT-03 | em `unir_arquivo`, o `return` do trecho que difere vira `break` (união parcial conta como inteira) | caiu | caiu |
| CT-04 | em `unir_arquivo`, o arquivo entra em `unidos` antes do laço (tentado conta como unido) | caiu | caiu |
| CT-05 | em `unir`, só a primeira fonte é percorrida | caiu | caiu |

```
FAIL: ... (ao_contrario=False)
AssertionError: Lists differ: [...] != [..., ('grande.bin', 0, 16777216), ('grande.b...)]
FAIL: ... (ao_contrario=True)
AssertionError: Lists differ: [...] != [..., ('grande.bin', 0, 16777216), ('grande.b...)]
Ran 1 test
FAILED (failures=2)
```

`forge-testes --vermelho` não foi usado: o diff não muda código de produção, e o vermelho desta correção é o teste da base na ordem contrária, acima. `bin/forge-mutante`: o diff não muda linha de guarda. A suíte inteira é a do CI.
