---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: f24be112e63baed6e04a6fb25cf49609bd89e360
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (PR 1615, `forge-copia varrer --apagar --entregues`, corte A1, E1.3052)

- ci: f24be112e63baed6e04a6fb25cf49609bd89e360 verde

`gh pr checks 1615` no head f24be112 (run 50603933752, headSha conferido, conclusão success): suíte partes 1 a 10, instalação, catraca, catraca (conferência), passos, pareceres, verificações longas e as 12 specs de mutação do diff passam; só pulam os checks de push na develop. Os dois commits depois dele (`487729600` review, `c3d3af5af` segurança) mexem só em `docs/reviews/` e `docs/security/`.

## Respostas pedidas no brief
- **Algum caminho apaga trabalho não enviado?** Não achei. Só sai a cópia da fila com `HEAD` igual ao da linha e o inode igual ao da linha, com a sujeira inteira (`sujeira()`, gitlink, ignorado salvo `.pyc`), com o `HEAD`, as refs locais, o reflog e as refs de `refs/worktree` e `refs/bisect` todos contidos num ramo vivo do `ls-remote` de agora, sem agente vigente (`agentes.json` relido logo antes do rename; ilegível segura) e sem processo com cwd, root ou fd nela (`/proc` ilegível segura). Mudança no rename volta ao nome (`fica-` se nem voltar). Sem gravar a linha `tentativa` no `limpeza.jsonl`, nada sai.
- **Algum caminho sai do sandbox?** Não. O modo recusa com `SANDBOX_RUNTIME` no ambiente, com estado por link ou cruzando o que o sandbox escreve, e com a config do principal onde o sandbox escreve. Nada novo no `allowWrite`, em `excludedCommands` nem em hook: o diff só toca `bin/forge-copia`, testes, specs de mutante e o fragmento do changelog. Não rodei o modo dentro do sandbox à mão (o classificador do auto mode barrou a chamada); a recusa está provada por `test_no_sandbox_recusa_e_nada_sai`.
- **O afrouxamento fica dentro da ordem do dono de 18/12 14:00?** Há afrouxamento real, e fica dentro: neste caminho saem as travas "sem PR aberto" e "sem uso há 60 min" do `--enviadas`. A ordem pede que a cópia saia ao enviar a branch com tudo no origin, árvore limpa, sem commit fora do remoto e sem agente vigente, e que valha para GitLab (por isso o `ls-remote` sem `gh`). O "uso há 60 min" é trocado por provas mais fortes (HEAD e inode da fila, agente relido, `/proc`). As duas travas seguem no `varrer` do fechar e no `--enviadas`. O título do PR leva `[afrouxa-regra: ordem do dono 18/12 14:00]`; o rótulo é do dono e ainda não está no PR (`labels: []`).

## Critério → teste → resultado
O desenho (`docs/arquitetura/copia-apaga-ao-enviar.md`, corte A1) é a especificação; o pedido não tem `CA-n`. Cada comportamento do corte A1 tem teste na classe `Entregues` (22 casos) de `tests/test_forge_copia_varrer.py`.
| Critério (corte A1) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Entregue limpa sai, com PR aberto, e registra | `test_entregue_limpa_e_enviada_sai_com_pr_aberto_e_registra`, `test_worktree_do_principal_entregue_sai` | tira "sem PR aberto" | passou; cai na base |
| Mudança, commit não enviado, ignorado ficam | `test_mudanca_commit_nao_enviado_e_ignorado_ficam`, `test_commit_so_numa_ref_da_worktree_fica` | trabalho não enviado | passou; caem na base |
| Agente vigente (ou `agentes.json` ilegível) fica, inclusive o vigente registrado depois da 1.ª leitura | `test_agente_vigente_ou_agentes_ilegivel_fica`, `test_vigente_registrado_depois_da_primeira_leitura_fica` | releitura antes do rename | passou; caem na base |
| Processo com cwd na cópia, ou `/proc` ilegível, segura | `test_processo_com_cwd_na_copia_fica`, `test_proc_ilegivel_conta_como_em_uso` | troca do "uso há 60 min" | passou; caem na base |
| HEAD ou inode diferente da linha fica; HEAD trocado entre conferência e rename volta ao nome | `test_head_ou_inode_diferente_da_linha_fica`, `test_head_trocado_entre_a_conferencia_e_o_rename_volta_ao_nome`, `test_escrita_no_rename_diz_o_motivo_dela` | nome reusado, janela do rename | passou; caem na base |
| Fila fora da forma, a mais nova por nome, link, grande, não regular | `test_linhas_fora_da_forma_nao_soltam_nada`, `test_vale_a_linha_mais_nova_de_cada_nome`, `test_fila_que_nao_e_arquivo_regular_recusa`, `test_fila_que_e_link_ou_grande_recusa_e_nada_sai` | 64 KiB, 7 dias, nome da lista positiva | passou; caem na base |
| `ls-remote` com rc diferente de 0, falho, acima do teto ou fora da forma: nada sai | `test_ls_remote_com_rc_diferente_de_0_da_none`, `test_ls_remote_falho_recusa_e_nada_sai`, `test_ls_remote_acima_do_teto_ou_fora_da_forma_da_none` | 60 s, saída vazia, lista positiva | passou; caem na base |
| Dentro do sandbox, estado por link ou no `allowWrite`, config do principal onde o sandbox escreve: recusa | `test_no_sandbox_recusa_e_nada_sai`, `test_estado_por_link_ou_no_allowwrite_recusa`, `test_principal_com_config_onde_o_sandbox_escreve_recusa` | sair do sandbox | passou; caem na base |
| `--entregues` só com `varrer --apagar`, sem `--enviadas` | `test_opcoes_fora_do_varrer_ou_com_enviadas_recusam` | argumentos | passou; cai na base |
| Regressão: `varrer` e `--enviadas` iguais | 53 testes herdados da classe `Varrer`, `Enviadas` e `Apagar` | comportamento anterior | passaram |

Lista completa das 22: o `forge-testes --vermelho` abaixo.

## Vermelho antes do verde
`bin/forge-testes --vermelho c59d4c9bf070bba8eccd3024abcdcb3a4402f61f --modulos tests.test_forge_copia_varrer`, rc=0 (rodado duas vezes, mesmo resultado):
```
vermelho: base=c59d4c9bf070 head=f24be112e63b módulos=test_forge_copia_varrer (restrito por --modulos)
contagem: não prova (passa na base)=53; prova (API ausente)=3; prova (asserção)=16; prova (exceção)=3
```
Os 22 testes `Entregues` estão entre os 22 que provam (conferido por nome na saída); os 53 que passam na base são os herdados.

Verde no head: `python3 -m unittest tests.test_forge_copia_varrer`, 75 testes, OK.

## Mutação
- `bin/forge-mutante --cobertura --base c59d4c9bf070bba8eccd3024abcdcb3a4402f61f`: toda linha de guarda mudada sai `coberta`; sem linha descoberta. Duas `isenta` com justificativa que confere com o código: o `for-each-ref` de `refs/worktree` (falha dele já faz `rc or rc_wt` segurar a cópia) e o filtro de `/proc` (`self` e `thread-self` não mudam o resultado). Seis `spec editada`: só realinhamento ao texto novo das linhas (`recente and uso_recente`, `registrar(... **entregue ...)`, `varrer(... a.entregues)`), sem trocar o que o mutante prova.
- Rodada local de `bin/forge-mutante` das 6 specs `v049-copia-apaga-ao-enviar*.json`: **não rodou**. Três tentativas saíram rc=2 sem executar nada ("máquina acima do teto: load1/nproc 1.00 no teto 0.75"; a carga do nó ficou em 6 a 8 em 4 núcleos, com os outros portões rodando). Sem veredito local. No lugar vale o CI do mesmo sha: as 12 specs do diff (`mutação (specs do diff)`, as 6 deste pedido e as 6 realinhadas) passam no run 50603933752. Pendência: se o Jarvis quiser a rodada local, rode com a máquina livre.

## Janela de carga (cgroup, `cpu.stat`)
Sem janela de início gravada (só li o `cpu.stat` ao fim das tentativas): usage_usec 5928108231, nr_throttled 13736, throttled_usec 5438540064; minutos depois, usage_usec 5945913333, mesmo nr_throttled. O `/proc/loadavg` (do nó, só como pista) ficou de 5,9 a 7,6 em 4 núcleos. O nó estava saturado e com throttling alto durante toda a rodada. Os testes que rodei (unitário e vermelho) são determinísticos e passaram nas duas rodadas; nenhum teste de velocidade ou E2E neste pedido.

## Bordas conferidas na leitura do diff contra o desenho
- A fila é lida por `openat` com `O_NOFOLLOW|O_NONBLOCK` (FIFO não bloqueia) e `fstat` regular; `nome` da lista positiva não deixa `.lixo` nem `..`; o caminho é montado pelo consumidor.
- `ls-remote` com `env -i`, ambiente positivo, teto de 60 s e `killpg`; saída vazia vira recusa, nunca "nada vivo".
- Worktree: a revisão em paralelo fica enquanto o outro agente está vigente; envio forçado (rebase) tira o head antigo do ramo vivo e a cópia fica.
- `stash` do clone cai em `--all`; o da worktree vive no principal e não se perde.
- Registro: `tentativa` antes do rename e `apagada` depois; falha da `apagada` só avisa.
- O desenho cita o desfecho `fica: <motivo>` no registro; o código só grava `tentativa` e `apagada` (A2).

## Achados
- A1 (recomendado) bin/forge-copia:823 · `GIT_ALLOW_PROTOCOL=https:ssh:file` no ls-remote; o desenho diz `https:ssh`. Sem exploração (config do principal é do dono), mas o `file` serve só ao teste: injetar no teste e alinhar ao desenho (mesmo ponto da segurança).
- A2 (recomendado) bin/forge-copia:1182 · o desenho item 8 prevê o desfecho `fica: <motivo>` no `limpeza.jsonl`; o código grava só `tentativa` e `apagada`. A `tentativa` sem par fica ambígua na medida (falhou ou o processo caiu). Gravar `fica` ou ajustar o desenho.
- A3 (recomendado) bin/forge-copia:860 · `em_uso` ignora o `OSError` de `/proc/<pid>/cwd` de processo de outro usuário (conta como livre); o desenho diz que o ilegível segura. Só o listar do `/proc` segura hoje. Documentar a exceção ou segurar.

## Cenários e resultado real
Sem E2E de navegador nem acessibilidade (ferramenta de linha de comando). Os cenários são os 22 casos `Entregues` e a regressão dos 53 herdados, todos verdes no head (75 de 75). Bug aberto: nenhum.
