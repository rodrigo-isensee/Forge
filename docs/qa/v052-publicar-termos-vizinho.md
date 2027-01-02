---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-termos-vizinho
commit: 72597da9dfbce49fbf9d12d5e0b7e4d3a6cf4c45
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, publicar termos com o módulo vizinho (PR 2122, E900.1978)

- ci: 72597da9dfbce49fbf9d12d5e0b7e4d3a6cf4c45 verde

## Escopo

Diff sobre a base 94e5d5d87d2a6ddda94ac426946b5187a6d877ac: uma linha no `setUp` de `tests/test_publicar_termos.py` e um fragmento em `changelog.d/`. Nenhuma linha de ferramenta, de guarda ou de configuração de teste mudou.

afrouxamento real: não. Nenhum teste nem asserção saiu ou mudou, nada foi pulado, e a linha nova só carrega o `forge_pareceres` do repositório antes de a montagem trocar a pasta da ferramenta. Os módulos em `bin` dessa pasta são um link para os do repositório, então o código exercitado é o mesmo. A recusa do termo proibido segue provada pela quebra da sonda S7.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.1974: o módulo passa sozinho | CT-01: módulo sozinho, base e head | primeiro carregamento do módulo na pasta temporária | passou no head; 3 falhas na base |
| O resultado não depende da ordem | CT-02 e CT-03: depois e antes de `tests.test_brief_gerar_sem_bash` | módulo já carregado por outro | passou no head |
| A recusa do termo proibido segue guardada | CT-04: quebra de propósito | detector que não acha nada | 11 falhas com a quebra |

## Sondas

- S1 · base, módulo sozinho · espera: 3 falhas · obtido: 16 testes, 3 falhas com FileNotFoundError do forge-copia
- S2 · base, depois de test_brief_gerar_sem_bash · espera: verde, o defeito fica mascarado · obtido: 33 testes, OK
- S3 · base, antes de test_brief_gerar_sem_bash · espera: 3 falhas · obtido: 33 testes, as mesmas 3 falhas
- S4 · head, módulo sozinho · espera: verde · obtido: 16 testes, OK
- S5 · head, depois de test_brief_gerar_sem_bash · espera: verde · obtido: 33 testes, OK
- S6 · head, antes de test_brief_gerar_sem_bash · espera: verde · obtido: 33 testes, OK
- S7 · head, bin/forge-check com o detector de termos anulado por `and False` · espera: o módulo cai · obtido: 16 testes, 11 falhas; arquivo restaurado depois

## Cenários e resultado real

Comando: `python3 -B -m unittest`, com os módulos na ordem de cada sonda, no máximo dois processos ao mesmo tempo. A base foi medida com o `tests/test_publicar_termos.py` de 94e5d5d8 na cópia de revisão (o único arquivo de código que difere do head), restaurado em seguida.

As três falhas da base: `test_t1_palavra_parecida_passa`, `test_t3_develop_sem_o_arquivo_fica_a_da_ferramenta` e `test_t8_projeto_segue_como_hoje`.

Vermelho antes do verde: o PR não traz teste novo; a prova é S1 contra S4.

Mutantes: o diff não muda linha de guarda nem traz spec. O job `mutação (specs do diff)` do run 53289197828 registrou `sem spec de mutação no diff: nada a provar`. Nada de mutação por spec nem suíte completa nesta máquina; as dez partes da suíte passaram no CI do head.

Acessibilidade, permissões de usuário e E2E de tela: n/a.
