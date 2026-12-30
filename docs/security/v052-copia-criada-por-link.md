---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criada-por-link
commit: a9254f1e1dfd4c5c698385787e988a1c64db4c37
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052-copia-criada-por-link (PR 1992, E900.1051, revalidação)

Gatilhos: controle do Forge (`hooks/agentes.py`)

- ci: a9254f1e1dfd4c5c698385787e988a1c64db4c37 verde

afrouxamento real: não. O delta só troca aceite por recusa: o erro ao examinar os objetos, que liberava, agora recusa. As conferências anteriores (link, repositório próprio, branch) e a leitura das pastas não mudaram; na recusa que já existia, muda só a ordem do texto.

Delta lido: `ec5c5d51b..a9254f1e1`, por `forge-check parecer delta`; no domínio, `hooks/agentes.py` e `tests/test_agentes_copia_por_link.py`.

## Achados

## Sondas

## Detalhe dos achados
- A1 fechado (`hooks/agentes.py:1041`): erro de leitura, de valor e de recursão recusam e ficam registrados. Prova: `test_objetos_que_nao_se_examinam_recusam` e `test_pastas_fundas_demais_recusam_e_registram`, mais as sondas abaixo.
- Byte NUL no caminho, fechado: recusa no disparo e na retomada, na primeira linha ou numa seguinte.
- A2 fechado: o limite da busca sob demanda está na docstring de `objetos_de_fora` (`hooks/agentes.py:1017`), uma das duas saídas pedidas.

## A pasta que some durante a leitura
Não foi achado modo de usar esse caminho para liberar o que devia recusar.
- Cada nível trata só o próprio sumiço (`hooks/agentes.py:1010`): a pasta que some não interrompe a leitura das irmãs, e `info/alternates` é lido depois, à parte.
- Sem a pasta de objetos inteira, o git não reconhece a cópia, e a conferência anterior recusa.
- Resta o limite já dito no parecer anterior: a conferência é do momento do disparo, e quem escreve na cópia pode mudá-la durante ou depois. O delta não o amplia.

## Classe percorrida
Hook inteiro, no disparo e na retomada, em repositório descartável; as linhas de corrida, na função.

| Forma | Resultado |
|---|---|
| `alternates` como pasta; `info` como arquivo comum | recusa, não deixa conferir |
| 1500 pastas aninhadas de verdade | recusa, não deixa conferir |
| `alternates` como fila, por link quebrado ou fora do UTF-8; link em ciclo | recusa |
| pasta que some, com `alternates` de fora | recusa |
| pasta que some, com link numa irmã | recusa |
| sem a pasta de objetos | recusa, pela conferência anterior |
| sem a pasta `info`, sem empréstimo | aceita, como deve |

## Fora do delta
A falha das conferências anteriores aos objetos segue a regra já existente de liberar com registro (`hooks/agentes.py:1073`), igual antes do PR. Não bloqueia; segue no relatório.

## Provas e ferramentas
- CI do head: suíte em 10 partes, mutação das duas specs, instalação e catraca verdes; pendente só `bateria (espera parecer)`.
- Rodado aqui: `tests.test_agentes_copia_por_link` (20 testes, OK) e as sondas da tabela.
- Falso positivo: a conferência sobre as 385 cópias reais da máquina, só leitura: nenhuma recusada, nenhum erro, no máximo 35 ms cada.
- Riscos aceitos: nenhum. Ferramenta que faltou: `gitleaks`; o delta foi lido inteiro, sem segredo.
