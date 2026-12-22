---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-seco
commit: e9326ba0bd0e32afaef3ae08438b03391b6eb5e7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049 (PR 1653, P2b da cópia leve: `forge-copia deps --selar --seco`, E1.3308, volta 1)

Escopo incremental: `19b456e38..e9326ba0b` (`forge-check parecer delta`): `bin/forge-copia` (`fora_da_copia` segue os links, `abrir_sem_link`, nomes e erros com `!r`, `raiz(topo)` sem git do PATH), 4 testes novos na classe `Selar`, `test_nao_roda_programa_do_path` com `git` falso, specs `-8` e `-9` (M51 a M66) e ajustes nas specs `-3`, `-6` e na base.

- ci: e9326ba0bd0e32afaef3ae08438b03391b6eb5e7 verde

`gh pr checks 1653` no run do próprio `e9326ba0b`: suíte 3.12 partes 1 a 10, python 3.14, `bateria (passos)`, `(verificações longas)`, `(pareceres)`, instalação, teto de pulados, `catraca`, `catraca (conferência)`, `mutação (lista das specs)` e as 11 specs do diff (`selar-seco`, `-2` a `-9`, `copia-leve-1`, `copia-limpar-seco`, `copia-varrer-seco-2`) verdes. Pendente só `bateria (espera parecer)`, que espera este parecer.

## Achados anteriores
- A1 (link encadeado): resolvido. `fora_da_copia` segue os links da espera (40 saltos, laço e absoluto recusam); `test_link_que_passa_por_outro_link_e_resolvido` cobre `dm/s -> .` com `dm/o -> s/../..`, encadeado de 3 níveis, laço `a<->b`, absoluto no meio, e o caso dentro que promove.
- A2 (casos de abuso sem teste): resolvido, ver tabela de abuso abaixo.
- A3 (`modelo.conferencia` sem mutante): resolvido, M63 em `-9.json`; o `--cobertura` lista `stacks/node-react/instalar.json:1` como coberta.

## Casos de abuso → teste
| Caso | Teste | Resultado |
|---|---|---|
| link encadeado | `test_link_que_passa_por_outro_link_e_resolvido` | prova (exceção na base) |
| nome com byte de controle (espera, link, erro) | `test_nome_com_controle_sai_escapado` | prova (asserção) |
| `git` falso no PATH | `test_nao_roda_programa_do_path` (node, npm e git falsos) | prova (asserção) |
| `.forge` do projeto trocado por link | `test_nivel_forge_do_projeto_como_link_recusa` | prova (asserção) |
| `deps-espera` trocado por link | `test_link_de_pasta_ou_para_fora_recusa` | prova (asserção) |
| pasta das cópias sem `raiz()` | `test_livres_no_sandbox_tem_a_pasta_das_copias` | prova (exceção) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 19b456e3802b --modulos test_forge_copia_deps`, rc=0:
```
vermelho: [1/1] test_forge_copia_deps H 23.4 s, B 23.0 s; 48 s no total
contagem: não prova (passa na base)=55; prova (asserção)=5; prova (exceção)=2
```
Provam: `link_de_pasta_ou_para_fora`, `nao_roda_programa_do_path`, `nivel_forge_do_projeto_como_link`, `nome_com_controle`, `nome_fora_do_formato` (asserção); `link_que_passa_por_outro_link`, `livres_no_sandbox_tem_a_pasta_das_copias` (exceção). Os 55 que passam na base já existiam (provados no parecer anterior contra `b673bde27`). Nenhum cai no head.

## Mutação
`bin/forge-mutante --cobertura --base b673bde27` no head: só `spec editada` das 3 specs antigas realinhadas (o `de` que ganhou `"deps"`); nenhuma linha de guarda sem mutante, e `instalar.json:1` coberta pelo M63. Specs novas `-8` (M51 a M58) e `-9` (M59 a M66, 16 mutantes). A mutação vale pelo job do CI no mesmo sha: as duas specs e as outras 9 passaram. Sobrevivente: nenhum.

## Outras provas
- Janela de carga, acessibilidade e E2E de navegador: n/a (ferramenta de linha de comando; a rodada à mão levou 48 s).
- Teste que não rodou: nenhum pulado na classe `Selar`.
