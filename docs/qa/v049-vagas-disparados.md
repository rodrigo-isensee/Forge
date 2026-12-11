---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vagas-disparados
commit: 4d4aacc27500925a10f072bf95f709bab58eaa93
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049 vagas-disparados (PR 1407, H1 das vagas cheias, E1.1568)

Base: o desenho `docs/arquitetura/v049-vagas-cheias-cortes.md` seção 3 (T1 a T13, ataques 1 a 10). Sem critério `CA-n` de UX: a obrigação é o critério de parada do desenho (o brief em voo ou já fechado sair como pronto, ou a leitura em dúvida virar lista parcial). Diff conferido contra a lista: 5 arquivos, só `bin/forge_disparados.py` (57 linhas) é código; não toca `forge-check`, hooks, catraca nem workflows.

## CI
- ci: 4d4aacc27500925a10f072bf95f709bab58eaa93 verde

CI do head (`gh pr checks 1407`, runs 48830477019 e 48830575315, ambos com headSha 4d4aacc2): suíte partes 1 a 10 verdes, instalação, verificações longas, teto de pulados e `catraca (conferência)` verdes; fora do exigido pelo parecer, só `bateria (espera parecer)` pendente (espera este parecer).

## Achados
- A1 (bloqueante) bin/forge_disparados.py:47 · Em projeto (raiz sem plugin.json) com git falho, arquivo_de_estado cai na raiz da worktree e ler_disparados devolve [] no lugar de None (ataque 9, critério de parada); T11 e T12 só cobrem o clone do Forge. Reproduzido; confirma o A1 da segurança.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Em voo sai (T1) | `test_t1_registro_em_voo_sai_como_disparado` | n/a | passou |
| Reselo com hash novo (ataque 3, T2) | `test_t2_reselo_...` | mesmo caminho, hash distinto | passou |
| Vencido conta (T3) | `test_t3_registro_vencido_ainda_conta` | `desde: 0` | passou |
| Interrompido fora (ataque 7, T4) | `test_t4_interrompido_fica_fora` | `interrompidos` | passou |
| Registro forjado (ataque 2, T5) | `test_t5_registro_forjado_fica_fora` | `..`, absoluto, controle, hash de 63 | passou |
| Lixo no registro (ataque 4, T6) | `test_t6_lixo_...`, `test_t6_desde_nao_numerico_nao_derruba` | item não objeto, `briefs` não lista, `desde` texto | passou |
| Fechados (ataque 5, T7) | 3 testes `test_t7_*` | `Cobre:` parcial, vazio | passou |
| Estado ilegível (ataque 1, T8) | `test_t8_estado_ilegivel_da_none` | 6 formas: symlink, FIFO, 1 MiB+1, aninhado, quebrado, raiz lista | passou |
| Estado ausente (T9) | `test_t9_...` | arquivo ausente | passou |
| Teto (ataque 6, T10) | `test_t10_...` | 256 passa, 300 dá None | passou |
| Sem diretório comum (ataque 8, T11) | 2 testes `test_t11_*` | `arquivo_de_estado` None; `.git` forjado | passou |
| Sem rede e git (ataque 9, T12) | `test_t12_...` | `subprocess.run`, `Popen`, `socket` trocados | passou |
| União sem repetição e ordenada (T13) | `test_t13_...` | par duplicado | passou |
| Ambiente isolado (ataque 10, AR-4) | `Base.setUp` | `HOME` e raiz temporários | passou |

17 testes, `python3 -m unittest tests.test_forge_disparados`: `Ran 17 tests ... OK`.

## Vermelho antes do verde
`bin/forge-testes --vermelho e6738ce26226c28416309cd2b438a43a034084d1 --modulos tests.test_forge_disparados` saiu 1 ("nenhum teste prova a mudança", 17 em "passa na base"): a ferramenta reverteu `bin/forge_disparados.py` mas, sendo arquivo novo, ele permaneceu na cópia da base (B=ok); é limite da ferramenta com arquivo novo, não falta de teste. Prova manual: cópia do HEAD sem `bin/forge_disparados.py` em `/tmp/claude-0/verm`, `python3 -m unittest tests.test_forge_disparados` deu `Ran 1 test ... FAILED (errors=1)` (módulo ausente: o vermelho do primeiro commit `b1bfa79e`, como o desenho previa).

## Mutantes
`bin/forge-mutante tests/mutantes/v049-vagas-disparados.json` não rodou: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado` (três tentativas). Prova equivalente à mão: cada mutante da spec aplicado numa cópia do HEAD, só os testes declarados, `python3 -B`: M1 a M8 morreram; controle sem mutação rc 0. Uma primeira rodada mostrou M7 sobrevivente por `.pyc` velho da cópia; refeita com `-B`, o M7 morre com `TypeError: lstat ... NoneType` (`ler_estado(None)`). `--cobertura --base e6738ce2` lista as 5 guardas do diff como cobertas (`:29` M8, `:33` M1, `:39` M2 e M6, `:48` M7, `:55` M4); nenhuma sem mutante. A spec tem os 5 mutantes do desenho mais M6, M7 e M8. A rodada oficial do `forge-mutante` fica pendente de carga baixa (não bloqueia: prova à mão com o mesmo conteúdo da spec).

## Janela de carga
Sem E2E nem rodada longa (testes de 0,08 s); a máquina estava no teto de carga (load1/nproc 1.00), o que só impediu o `forge-mutante`.

## Cenários e resultado real
Um achado (A1, bug em docs/qa/bugs/v049-vagas-disparados-projeto-git-falho.md): com raiz de projeto e `.git` apontando para gitdir inexistente, `ler_disparados(raiz, [(C, A, [])], set())` devolve `[]`, não `None`; falta o teste que o pegaria (T11 e T12 usam o clone do Forge). No resto, o `None` nunca vira lista parcial: nos 6 formatos ilegíveis o resultado é `None`, o teto dá `None` e não os 256 primeiros, e `arquivo_de_estado` None dá `None` pelo guarda explícito (sem ele, `ler_estado(None)` estoura `TypeError`, provado em M7).
