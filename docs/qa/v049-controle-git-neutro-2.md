---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: d3a4f9400c5fc2aa8e37fd8f42fa5ed0d23031ef
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 4
data: 2026-12-26
---
# QA: v049, estado da árvore antes e depois da suíte (PR 1742, E1.3978)

- ci: d3a4f9400c5fc2aa8e37fd8f42fa5ed0d23031ef verde

As dez partes da suíte, a mutação das quatro specs do diff, o teto de pulados, a instalação e a `catraca` concluíram com sucesso neste commit.

## Parecer
**Reprovado**, porque há afrouxamento que o PR não declara (A1 e A2). No uso comum o código faz o esperado, e a suíte real reprovou toda mudança que plantei e aceitou a árvore parada.

**Afrouxamento real: sim.** Comparei a develop (`2ded76de5`) com este commit em repositório de brinquedo, nos 7 lugares do PR:

| Situação (a develop reprova, este commit não) | Lugares | No PR |
|---|---|---|
| Filtro obrigatório que já falhava | 7 | declarada, à espera do dono |
| Filtro obrigatório que passa a falhar | 7 | declarada |
| Programa do filtro muda | 7 | declarada |
| Programa do filtro some | 7 | declarada |
| Monitor deixa de esconder mudança anterior | 7 | declarada |
| Filtro por processo, não obrigatório, que já falhava | 7 | **não (A2)** |
| Resposta do filtro que muda por dado externo | 7 | **não (A2)** |
| `.gitmodules` ilegível, com submódulo no índice | 7 | **não (A1)** |
| Submódulo de pasta apagada, escondido por `diff.ignoreSubmodules` na config do usuário | cópia, worktree e subpasta | **não (A1)** |
| `core.hooksPath` sem valor na config do usuário | cópia, worktree e subpasta (nos outros 4 o meu ensaio não montou) | **não (A3)** |
| `core.quotePath` do usuário trocado, com nome acentuado | cópia, worktree e subpasta | **não (A3)** |

A contagem do autor das cinco situações declaradas confere: 35 casos em 35. **Sobra situação fora das cinco.** A aceitação das cinco é do dono e não pesou neste veredito.

## Achados
- A1 (bloqueante) scripts/suite-paralela.py:543 · `.gitmodules` ilegível, ou submódulo apagado que a config passa a esconder durante a suíte: a develop reprova, aqui passa, e o PR não declara. Corrigir ou declarar.
- A2 (bloqueante) scripts/suite-paralela.py:537 · Filtro por processo não obrigatório que já falhava, e filtro cuja resposta muda por dado externo: a develop reprova, aqui passa (7 lugares cada), e o PR não declara. Declarar.
- A3 (recomendado) scripts/suite-paralela.py:547 · `core.hooksPath` sem valor e `core.quotePath` trocado: só a develop reprova, e o PR diz que o que sobra vem de não rodar programa. Nenhum perde mudança da árvore; declarar com a causa certa.
- A4 (recomendado) scripts/suite-paralela.py:589 · "a leitura dos arquivos falhou" não diz qual submódulo ou arquivo nem o que fazer; com o `.git` do submódulo estragado, quem lê não sabe onde olhar. Nomear o caminho e a ação.

## Critério → teste → resultado
Correção sem especificação de tela: os critérios são os itens do brief. Acessibilidade: n/a (sem interface).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Commit durante a suíte é aceito | CT-01 suíte real | árvore limpa antes e depois | passou |
| Mudança durante a suíte reprova | CT-02 arquivo solto, arquivo já sujo | arquivo novo e já listado | passou |
| Submódulo limpo e sujo | CT-03 suíte real | parado aceita, mudado reprova | passou |
| Submódulo aninhado | CT-04 suíte real | segundo nível | passou |
| O recado diz o que fazer | CT-05 | leitura que falha | não passou em parte (A4) |
| Contagem de 35 casos | CT-06 lado a lado | 7 lugares | passou |
| Nada sobra fora das cinco situações | CT-07 lado a lado | filtro, `.gitmodules`, config do usuário | não passou (A1, A2, A3) |

## Cenários e resultado real
O orquestrador real (`scripts/suite-paralela.py`) deste commit, em cópia descartável cuja suíte tem um só módulo, que faz a ação durante a rodada:

| Caso | Saída |
|---|---|
| Nada muda | OK |
| Commit durante a suíte | OK |
| Arquivo solto criado | reprova: a árvore de trabalho mudou, lista `novo.txt` |
| Arquivo já sujo, editado de novo | reprova: o conteúdo mudou, `solto.txt` |
| Submódulo limpo, parado / sujado | OK / reprova: `s/(git status)`, `s/a.txt` |
| Submódulo já sujo, parado / editado | OK / reprova: `s/a.txt` |
| Commit com submódulo parado | OK |
| Aninhado limpo, parado / sujado | OK / reprova: `s/n/(git status)`, `s/n/a.txt` |
| Aninhado já sujo, editado | reprova: `s/n/a.txt` |
| `.git` do submódulo estragado | reprova: a leitura dos arquivos falhou |

Nenhum dos recados de reprovação diz o passo seguinte; os que trazem o caminho bastam para achar a mudança.

## Testes, vermelho e mutantes
- `tests.test_controle_git_neutro`: 66 testes, OK.
- Vermelho, `forge-testes --vermelho 883c2bb21 --modulos test_controle_git_neutro`, rc=0:

```
vermelho: base=883c2bb21b4a head=d3a4f9400c5f módulos=test_controle_git_neutro (restrito por --modulos)
revertidos à base: changelog.d/v049-controle-git-neutro-2.md, scripts/suite-paralela.py
contagem: não prova (passa na base)=46; prova (API ausente)=2; prova (asserção)=16; prova (exceção)=2
```

- Mutantes: 29 declarados, sem equivalente. Os quatro jobs de mutação do CI neste commit passaram, e não rodei a mutação à mão (brief: vale o CI).
- Cobertura, `forge-mutante --cobertura --base 2ded76de5`: nenhuma linha de guarda sem mutante; uma isenção, na linha que saiu de `estado_da_arvore`.

## Não verificado
- A suíte completa (fica no CI).
- Os 670 casos do autor: refiz as cinco situações e montei os casos de fora com ensaio meu.
- Mudança na config do git do sistema e gancho por `hook.<nome>.event` (git 2.53 aqui).
