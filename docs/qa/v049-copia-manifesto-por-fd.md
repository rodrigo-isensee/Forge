---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-manifesto-por-fd
commit: 73680e8e49fded8ed1794de2567a7ccdc4cbb79d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 (P2a da cópia leve, manifesto por fd, classe C)

- ci: 73680e8e49fded8ed1794de2567a7ccdc4cbb79d verde

`gh pr checks 1632` no head: concluídos e verdes todos os checks (suíte 3.12 partes 1 a 10, python 3.14, instalação, passos, verificações longas, teto de pulados, mutação das specs do diff, mutação da lista), fora `bateria (espera parecer)`, que espera o parecer.

## Escopo testado
Diff do head contra a base `e21105d0`: `bin/forge-copia` (`abrir_regular`, `conteudo`, `resumo`, `manifesto` por fd), `tests/test_forge_copia_deps.py` (classe `ManifestoPorFd`), spec de mutantes `tests/mutantes/v049-copia-manifesto-por-fd.json`, fragmento de changelog. Sem especificação de UX nem contrato de API (ferramenta de linha de comando); as obrigações são o requisito P2.5/P2a do desenho da cópia leve (arquivo lido por fd, sem seguir link, sem pendurar em FIFO, mesma lista de saída).

## Achados
- A1 (recomendado) tests/mutantes/v049-copia-manifesto-por-fd.json:1 · a rodada local dos 7 mutantes não rodou (máquina acima do teto, load1/nproc 1.00); vale a saída verde do check de CI `mutação (specs do diff)` no head. Nenhuma guarda do diff está sem mutante.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| P2.5: mesma lista de saída que o `os.walk` | `test_mesma_lista_de_saida_que_o_os_walk` (8 itens: pasta, link, arquivo de 1 MiB + 3, modo 755) | arquivo maior que um bloco, link, pasta aninhada | passou (refatoração: passa também na base, como deve) |
| P2.5: FIFO no lugar do arquivo recusada sem pendurar | `test_fifo_no_lugar_do_arquivo_e_recusada_sem_pendurar` (processo à parte, teto 10 s) | FIFO | passou; vermelho na base (exceção) |
| P2.5: FIFO trocada entre o stat e o open | `test_fifo_trocada_entre_o_lstat_e_o_open_e_recusada` | corrida stat/open | passou; vermelho na base (exceção) |
| P2.5: raiz que é link não é seguida | `test_raiz_que_e_link_nao_e_seguida` | raiz link | passou; vermelho na base (asserção) |
| P2.5: subpasta trocada por link depois do stat | `test_subpasta_trocada_por_link_depois_do_lstat_nao_e_seguida` | corrida stat/descida | passou; vermelho na base (asserção) |
| Regressão: demais usos de `conteudo`/`resumo` | os 24 testes de `Modelo` | link na âncora, config como link, modelo alterado | passaram |

## Cenários e resultado real
- Afetados: `python3 -m unittest tests.test_forge_copia_deps`: 29 testes, OK, 13,6 s.
- Vermelho antes do verde: `bin/forge-testes --vermelho e21105d013b71202c366fe670874cb46f20ab7e2 --modulos test_forge_copia_deps`, rc=0:
  `vermelho: base=e21105d013b7 head=73680e8e49fd módulos=test_forge_copia_deps (restrito por --modulos)`; 4 de 5 testes da classe nova provam (2 exceção, 2 asserção); o quinto é de equivalência de saída e passa na base por desenho.
- Mutação: spec com 7 mutantes, um por guarda mudada no diff (fstat do tipo, mensagem de recusa, O_NONBLOCK, O_NOFOLLOW do arquivo, O_NOFOLLOW da pasta, fechamento da pasta, laço da pilha). Conferida contra o diff: nenhuma guarda sem mutante. Local: `bin/forge-mutante` recusou por carga ("load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"), três tentativas; sem veredito local. CI: check `mutação (specs do diff) (tests/mutantes/v049-copia-manifesto-por-fd.json)` pass no head.
- Leitura do diff: o descritor da pasta que abriu mas cuja listagem falhou fica na pilha e é fechado no `finally`; sem vazamento. Subpasta que não abre fica de fora, como no `os.walk`. Sem achado de defeito.
- Janela de carga: o cgroup não tem `cpu.pressure`; `cpu.stat` no início `usage_usec 18065881082`, `throttled` não lido por truncamento; carga da máquina (load1 18, 4 CPUs) alta, por isso só afetados rodaram. Resultado do módulo é determinístico (sem espera fixa, teto de 10 s nos filhos), sem instabilidade vista.
