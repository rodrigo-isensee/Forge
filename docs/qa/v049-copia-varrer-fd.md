---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-fd
commit: 11d174c975295054701333fd0057f171a27b8541
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-copia-varrer-fd (PR 1323, E1.981)

- ci: 11d174c975295054701333fd0057f171a27b8541 verde

## Achados
- A1 (recomendado) bin/forge-copia:722 · `casa` e `lixo` abertos em varrer() nunca são fechados (o `lixo` já vazava antes); só o ramo de falha de abrir_pasta fecha. O processo sai logo, mas um `try/finally` com os.close deixa o fd sempre fechado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 da 0.49.3 fechado: troca da pasta logo antes do rename não move pasta de fora | VarrerPorFd ataque_1 e ataque_2 (troca dupla) | pasta de fora para a área gravável | passou; vermelho na base |
| Troca depois do rename: o git confere o inode movido, não apaga a suja | ataque_5 + mutantes M5, M7 | caminho x inode | passou; vermelho na base |
| Falha fechada: pasta das cópias trocada ou que não abre, a cópia fica | ataque_3, ataque_4 + M1 a M4 | pasta trocada; fd que não abre (sai 2) | passou; vermelho na base |
| .lixo trocado recusa | ataque_6 (M3) | .lixo trocado | passou (a base já recusava) |
| Nada afrouxa: caminho sem troca igual ao anterior | ataque_7 + 38 testes de test_forge_copia_varrer | cópia limpa sai, .lixo vazio | passou |

## Cenários e resultado real
- Janelas de corrida lidas no diff: rename por `src_dir_fd=casa`/`dst_dir_fd=lixo` (o nome trocado move o que está nele, nunca o alvo); `mesma()` confere dev+ino do caminho que o git vê contra o inode movido antes de `conferida`; a volta também vai pelos fds. Sem janela por caminho que sobre.
- Testes tocados, um por vez, FORGE_SUITE_PROCS=1: `tests.test_forge_copia_varrer` 38 OK; `tests.test_forge_copia.VarrerPorFd` 7 OK.
- Vermelho antes do verde (`forge-testes --vermelho 02765407c9d4e919dca36ceb405daca433aec0b4 --modulos test_forge_copia`): `contagem: não prova (passa na base)=153; prova (asserção)=5`, rc=0; ataques 1 a 5 provam, 6 e 7 guardam o que a base já fazia.
- Mutação: `bin/forge-mutante tests/mutantes/v049-copia-varrer-fd.json`: M1 a M5, M7, M8 morreram; M6 equivalente declarado e aceito (o git também reprova o caminho ilegível; o ramo roda no ataque 1). Sem sobrevivente. `--cobertura --base 02765407c9d4e919dca36ceb405daca433aec0b4`: só 2 linhas "coberta ... declarado, não provado", sem condição sem mutante. M21 reancorado em v049-copia-varrer-apagar-3.json confere com a linha nova (AR-12).
- Sonda extra minha: trocar `dst_dir_fd=casa` por `lixo` na volta do rename derrubou 5 testes; revertido, árvore limpa.
- CI do head: `gh pr checks 1323` com tudo verde no sha, fora os checks que esperam o parecer.
