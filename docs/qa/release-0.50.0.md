---
tipo: qa
contrato: 1
pedido: release-0.50.0
branch: melhoria/v049-repo-codigo-brief
commit: d84a02182e8c75ba57d7bbddf3138febf2d8f984
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: PR 1546, repositório de código do pedido no brief, proximo e entrega (E1.3)

Parecer sobre o head d84a0218 (diff contra a base b384603f: bin/forge-check 184 linhas, o módulo de teste novo, a spec de mutantes e o fragmento do changelog). Plano nascido do texto do PR, com o código lido só para conferir o diff.

## Achados
- A1 (bloqueante) bin/forge-check:5020 · R-QA: guardas mudadas sem mutante declarado. `forge-mutante --cobertura --base b384603f` lista 32 (ex.: mesmo_repositorio 5006-5038, 9865, 10916, 11415, 11479, 12274, 12331, 13689); a spec declara 11. Declare um por guarda ou o equivalente justificado.
- A2 (bloqueante) bin/forge-check:5020 · R-REVIEW: 184 linhas de código acima do teto de 150 por item, sem `teto: excedido, 184 linhas, <motivo>` no corpo do PR nem corte. Explica o `catraca (conferência)` vermelho: defeito do PR, não espera de parecer.

## Critério → teste → resultado
| Critério (do PR) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com a linha, selar/conferir/mensagem leem Base-sha, Revisar-sha e M1 no repositório do código | Selar: brief completo sela; selar sem as três reprovas | branch só no repositório do código | passou |
| Sem a linha, nada muda | Selar: sem a linha nada muda; brief completo sem a linha reprova como antes | projeto de um repositório só | passou (não prova na base, como esperado) |
| P5, M1 e citação de sha seguem reprovando no repositório do código | Selar: Base-sha fora da branch; branch só local; branch nova com Base-sha do controle; sha do controle sem a marca | limite do P5 e do M1 | passou |
| `brief gerar` sem `--codigo-em` usa a linha | testes do módulo e `test_brief_repo_fora_gerador` (CI) | n/a | módulo passou; o gerador aguarda a suíte do CI |
| `proximo` e `entrega` leem o git do repositório do código | Proximo: head da branch; sem a linha o head não se lê | n/a | passou |
| Falha fechada: caminho que não é git rc 3, linhas divergentes rc 2 | Recusa: todos os comandos; linhas divergentes | caminho inválido, divergência | passou |
| `--raiz` que já é cópia do código não troca | MesmoRepositorio: worktree do código | `--git-common-dir` | passou, mas a guarda não tem mutante (A1) |

## Cenários e resultado real
- Módulo novo, na cópia própria: `python3 -m unittest tests.test_repo_codigo_ferramentas` rodou 20 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_repo_codigo_ferramentas` fecha com `contagem: não prova (passa na base)=6; prova (API ausente)=1; prova (asserção)=11; prova (exceção)=2`. Os 6 que passam na base são os de "sem a linha, nada muda", esperado.
- Caso de projeto com um repositório só, sem regressão: os testes "sem a linha" passam no head e na base. Os módulos já existentes dependem da suíte do CI, ainda pendente.
- Mutantes da spec (`tests/mutantes/v049-repo-codigo-brief.json`): não rodei aqui. `forge-mutante` recusou por carga da máquina acima do teto (load1/nproc 1.00, teto 0.75; semáforo indisponível no sandbox), sem veredito. O check `mutação (specs do diff)` do CI concluiu verde; não consegui ler o log dele (host de logs fora da rede liberada), então só o resultado do check conta.
- Cobertura dos mutantes: `forge-mutante --cobertura` lista 32 linhas sem mutante (A1).
- Janela de carga: `cpu.pressure` não existe neste cgroup e o `cpu.stat` não foi lido; a rodada de testes foi curta e o veredito da carga vem do próprio `forge-mutante`.

## Estado do CI no head
`gh pr checks 1546`, na última leitura: 7 fail, 15 pass, 6 skipping. Vermelhos: `catraca`, `catraca (conferência)`, `bateria` (agregador) e a suíte (python 3.12) nas partes 4, 6, 7 e 9 de 10. Li o log só da catraca; o dos jobs da suíte fica em host de logs fora da rede liberada, então a causa das 4 partes vermelhas não foi lida (pode ser do PR ou de carga) e o dono do PR a confirma antes do reenvio. Sem o `- ci:` verde: o CI do head não está verde. Os checks vermelhos da catraca têm causa própria (A1, A2, e o rótulo `afrouxa-regra` que `R-CONFORMIDADE` exige para qualquer mudança em `bin/forge-check`, hoje sem rótulo; decisão do dono, não do QA). Não é só espera de parecer.
