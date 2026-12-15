---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-limpa-wt-ao-fechar
commit: b8b056184d7c11a61ed3a15590db6598b27214a0
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1485, volta 1, E1.2160: o atalho dos projetos limpa .forge/wt ao fechar)

Revalidação só do delta desde 620b5473 (`scripts/jarvis`, `tests/test_jarvis_limpa_wt.py`, specs de mutantes -2 e -3; o resto do diff são pareceres de outros portões).

## Critério → teste → resultado
| Critério | Teste (tests/test_jarvis_limpa_wt.py) | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do QA: .forge/wt pasta de verdade sem config.json não limpa | test_so_limpa_num_projeto_com_forge_wt_pasta_de_verdade (caso sem-config) | projeto sem config.json | passou; cai na base 620b5473 |
| A2 da segurança: .forge inteiro como link nunca é seguido | o mesmo teste (caso forge-link) | link para o .forge de outro projeto | passou; cai na base |
| A1 da segurança: só limpa na raiz do git (subpasta de outro repositório não limpa) | test_projeto_numa_subpasta_de_outro_git_nao_limpa | projeto em subpasta de git com origin | passou; cai na base |
| Controle positivo: o projeto de verdade, ao lado dos casos negativos, limpa | o mesmo teste dos negativos, última asserção | fixture agora é raiz de git | passou |
| Os demais testes do módulo (rc preservado, teto, desligamento, ferramenta do plugin, tmux, nome hostil) | sem mudança no corpo | fixture agora faz git init | passam (44 testes) |

## Cenários e resultado real
- Delta lido: duas condições novas na guarda (`-L .forge` e `git rev-parse --show-toplevel` igual a `pwd -P`), fixture `criar_projeto` com `git init`, três casos negativos novos. Nada fora do corte.
- Afetados à mão no head: `python3 -m unittest tests.test_jarvis_limpa_wt tests.test_sessao_automatica`: 44 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 620b5473 --modulos test_jarvis_limpa_wt` rc=0; saída: `test_projeto_numa_subpasta_de_outro_git_nao_limpa · H=ok · B=falha · prova (asserção)`, `test_so_limpa_num_projeto_com_forge_wt_pasta_de_verdade · H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=11; prova (asserção)=2 (os 11 já existiam e não mudaram de intenção).
- Mutantes: `bin/forge-mutante --base 620b5473 tests/mutantes/v049-jarvis-limpa-wt.json tests/mutantes/v049-jarvis-limpa-wt-2.json tests/mutantes/v049-jarvis-limpa-wt-3.json` rc=0, saída `base=620b5473705d55551fe50f89f553c3a8d69c75ae mb=620b5473705d55551fe50f89f553c3a8d69c75ae rev=b8b056184d7c11a61ed3a15590db6598b27214a0`; 18 de 18 morreram, nenhum sobrevivente. Os novos: a condição do config.json (scripts/jarvis:131, o meu A1), `-L .forge` (131) e a raiz do git (132).
- Cobertura dos mutantes contra o diff: cada linha de guarda mudada na volta (131 e 132) tem mutante declarado.
- Janela de carga (cgroup, cpu.stat; sem cpu.pressure): início da rodada, load1/nproc 0.00 (leitura do forge-mutante); fim, nr_throttled 98311 contra 91230 do parecer anterior (a janela entre rodadas não é medida; os testes têm folga contra o teto de 15 s).
- A1 do parecer anterior: resolvido.
- ci: b8b056184d7c11a61ed3a15590db6598b27214a0 verde
- `gh run view` do run CI do sha b8b05618: conclusão success; só pulados os jobs de push na develop e a cobertura informativa. Os checks do PR hoje estão no head 4b20410e (parecer de segurança, só docs/): em andamento, sem vermelho; a catraca vermelha de um run antigo do b8b05618 foi refeita em verde.

## Decisão
Aprovado: o delta fecha o A1 do QA e as sondas da segurança com teste que cai na base e mutante que mata cada condição nova.
