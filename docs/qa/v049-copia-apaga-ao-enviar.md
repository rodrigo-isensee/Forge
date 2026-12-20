---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: 3c442e34af6a06a0c73db481e8816592b82bf234
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (PR 1615, `forge-copia varrer --apagar --entregues`, corte A1, volta E1.3052)

- ci: 3c442e34af6a06a0c73db481e8816592b82bf234 verde

`gh pr checks 1615` no head 3c442e34 (run 50680649915, headSha conferido, conclusão success): suíte partes 1 a 10, instalação, catraca, catraca (conferência), passos, pareceres, verificações longas e as 14 specs de mutação do diff (inclui `-7` e `-8`) passam; só pulam os checks de push na develop.

## O que mudou (`forge-check parecer delta`, de f24be112 a 3c442e34)
Domínio do QA: `bin/forge-copia`, `tests/test_forge_copia_varrer.py` e 6 specs de mutante (`-3`, `-7`, `-8` e 3 realinhadas). Relido o diff inteiro. O parecer anterior (commit f24be112, aprovado, achados A1 a A3 recomendados) vale no resto; esta volta reexamina só o delta.

## Respostas do brief (revalidadas no delta)
- **Algum caminho apaga trabalho não enviado?** Não achei, e o delta fecha dois furos que a segurança apontou: o `--entregues` agora passa `pr_mesclado=False` por `conferir_entrada`, `avaliar`, `sujeira`, `conferida` e as duas conferidas do `remover`, então nem o `gh` nem o git com rede rodam na cópia; commit só local feito no meio da conferência segura a cópia. A fila exige `head` sha40 minúsculo e `dev`/`ino` inteiros. Falha do `rmtree` grava o desfecho `fica: não consegui apagar (...)` e relança.
- **Sai do sandbox?** Não. O delta só toca `bin/forge-copia`, testes e specs; nada no `allowWrite`, em `excludedCommands` nem em hook. `GIT_ALLOW_PROTOCOL` passa a ser `https:ssh` no código; o `file` só entra pelo teste (`PROTOCOLOS += ":file"`).
- **Afrouxamento real, dentro da ordem do dono de 18/12 14:00?** Segue como no parecer anterior: há afrouxamento real (saem as travas "sem PR aberto" e "sem uso há 60 min" do `--enviadas`, trocadas por HEAD e inode da fila, agente relido e `/proc`), dentro da ordem. O delta aperta, não afrouxa.

## Critério → teste → resultado (só o delta)
| Item do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem PR mesclado nem gh na cópia | `test_sem_pr_mesclado_nem_gh_na_copia` | gh na cópia da worktree | passou; cai na base |
| Config trocada depois da conferência não roda git com rede | `test_config_trocada_depois_da_conferencia_nao_roda_na_copia` | uploadpack hostil | passou; cai na base |
| Commit durante a conferência segura, sem gh (2 ganchos) | `test_commit_durante_a_conferencia_fica_sem_gh` | janela entre conferência e rename | passou; cai na base |
| `ls-remote` só https e ssh (A1 do QA) | `test_ls_remote_so_por_https_ou_ssh` | protocolo `file` | passou; cai na base |
| `head` fora de sha40, `dev`/`ino` não inteiros: nada sai | `test_head_fora_de_sha40_ou_marca_sem_int_nao_solta` | forma da linha da fila | passou; cai na base |
| `rmtree` falho grava `fica` (A2 do QA) | `test_rmtree_falho_grava_o_desfecho_fica` | par da `tentativa` | passou; cai na base |
| Regressão: 75 testes anteriores | classes `Entregues`, `Enviadas`, `Varrer`, `Apagar` | comportamento anterior | passaram |

## Vermelho antes do verde
`bin/forge-testes --vermelho f24be112e63baed6e04a6fb25cf49609bd89e360 --modulos tests.test_forge_copia_varrer`, rc=0:
```
vermelho: base=f24be112e63b head=3c442e34af6a módulos=test_forge_copia_varrer (restrito por --modulos)
contagem: não prova (passa na base)=53; prova (API ausente)=3; prova (asserção)=25
```
Os 6 testes novos acima estão entre os que provam (`H=ok · B=falha · prova (asserção)`, conferido por nome). Verde no head pelo CI (partes 1 a 10).

## Mutação
- `bin/forge-mutante --cobertura --base f24be112e63baed6e04a6fb25cf49609bd89e360`: as linhas de guarda mudadas saem `coberta` (609, 971, 1162, 1180, 1196, 816 com `-7`). As 6 linhas `sem mutante` em `bin/forge-copia:815` são operandos antigos da mesma condição, que a linha acrescentada empurrou na leitura por delta; contra a base do pedido (`--base c59d4c9bf070`) a linha 815 sai `coberta` pelas specs `v049-copia-apaga-ao-enviar.json`, `-2.json` e `-7.json`. Sem lacuna real.
- Rodada local de `bin/forge-mutante` (`-8.json --base f24be112`): **não rodou**, saiu rc=2 sem executar ("load1/nproc 1.00 no teto 0.75"; semáforo indisponível no sandbox). Sem veredito local; vale a mutação do CI no mesmo sha: `mutação (specs do diff)` das 14 specs, incluindo `-7` e `-8`, passa no run 50680649915.

## Janela de carga (cgroup, `cpu.stat`)
Sem janela de início gravada (só li `cpu.stat` ao fim: usage_usec 22937856533, nr_periods 74510). O nó estava acima do teto do `forge-mutante` durante a rodada; o vermelho (107 s, determinístico) rodou e deu veredito. Não há teste de velocidade nem E2E neste pedido.

## Achados
- A3 (recomendado) bin/forge-copia:860 · segue aberto do parecer anterior e fora do delta: `em_uso` ignora o `OSError` de `/proc/<pid>/cwd` de processo de outro usuário (conta como livre); o desenho diz que o ilegível segura. Documentar a exceção ou segurar.

## Cenários e resultado real
Sem E2E de navegador nem acessibilidade (ferramenta de linha de comando). Bug aberto: nenhum.
