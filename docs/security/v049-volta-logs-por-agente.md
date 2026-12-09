---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-volta-logs-por-agente
commit: 117e075ab0d2d0599e78c3145e932e362840ce35
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1345, logs da volta por agente, E1.1094)

1ª rodada, código no head 117e075a (BRIEF-VOLTA-LOGS-DE-NOME-COMUM, E1.1090). Li o diff inteiro contra a develop: `bin/forge-check` (`gerar_volta` passa a usar `provas_do_pq` e ganha a linha do Entregar; `provas_do_pq` leva o log a /tmp quando a subpasta de /tmp é comum; sai `PROVAS_DO_PQ`), os dois testes e a spec de mutantes. O commit seguinte (8ab88dff) só traz o parecer do review. CI do PR no head 8ab88dff (mesma árvore de código): suíte 1 a 10, instalação, bateria e catraca verdes; pendentes só `bateria (espera parecer)`, que espera este parecer, e `catraca (espera rótulo)`, que espera o rótulo do dono.

- ci: 8ab88dff4ef6548f1bc268a6a4067f2986a44a2b verde

Testes do delta, um por vez (`FORGE_SUITE_PROCS=1`): `python3 -m unittest tests.test_rascunho_por_agente`, 10 testes OK; `tests.test_volta_por_delta.BriefDeVolta.test_gera_blocos_copiados_decisoes_achados_e_prova`, OK.

## Gatilhos
Gatilhos: controle do Forge (conferência do brief, EJ 88 e EJ 96), caminho de arquivo montado de variável de ambiente

## Achados

## Sondas

## Detalhe dos achados
**Não afrouxa regra.** O diff não toca a conferência do brief: o laço da EJ 88 (Entregar com pasta comum de /tmp), o da EJ 96 e o da EJ 101 (PQ que lê ou grava em /tmp) e `TMP_PROPRIO` estão iguais à develop. A mudança está só no gerador: o brief gerado passa a cumprir a conferência (o Entregar nomeia o log que o PQ lê) em vez de cair nela. O rótulo que o `forge-abrir-pr` pede por tocar `bin/forge-check` é decisão do dono; a minha leitura é que não há afrouxamento.

**Log em /tmp com a subpasta sem o pedido nem a marca da sessão (a pergunta do brief).** Sondei `provas_do_pq("v049", "melhoria/x", "dev")` com seis TMPDIR: `/tmp` e `/tmp/comum/p1` dão `/tmp/forge-{mutantes,pronto}-v049-melhoria-x-dev.log`; `/tmp/claude-0` e `/tmp/v049-x` ficam na pasta; `/var/x` fica; `/tmp/v049/../../etc` cai em /tmp (a forma segura do G-5 recusa o `..`). Não abre caminho realista:
- Sobrescrita entre agentes: o nome tem pedido, branch e papel; só colide o mesmo papel na mesma branch do mesmo pedido, que a regra de um escritor por branch (Z10) já exclui, e é a mesma colisão que o primeiro brief já tinha quando o TMPDIR caía em /tmp. O desenho anterior (`${TMPDIR:-/tmp}/forge-mutantes.log`, comum a todos) era pior.
- Leitura de prova alheia: `motivo_da_prova` (bin/forge-check:4336) exige `head=<sha40>` do head entregue na 1ª linha, `rc=0` na última, e na mutação o `rev` do head e o hash de cada spec da branch; um log de outro pedido, branch ou head é recusado, e um do mesmo head é a mesma prova. A leitura tem teto (`TETO_DA_PROVA`). O log é autodeclarado nos dois desenhos: quem escreve no TMPDIR da sessão escreve em /tmp, então /tmp não dá a ninguém poder novo de forjar a prova.
- Outro usuário local pré-criando o nome previsível em /tmp: a /tmp tem sticky bit e o ambiente tem `fs.protected_symlinks=1` e `fs.protected_regular=2`, então symlink ou arquivo de outro dono vira só falha de escrita (negação de serviço do próprio PQ, que a conferência acusa). Num host sem essas proteções o risco é o clássico de /tmp, mas pede um segundo usuário local hostil na estação do dono, fora do modelo de ameaças do Forge; e o caso só ocorre com TMPDIR numa subpasta comum de /tmp (o do CI), não na sessão do agente (`/tmp/claude-<uid>`, que fica). Recomendação, não achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os testes do delta e a sonda direta de `provas_do_pq`; gitleaks, Semgrep, zizmor e actionlint ausentes do PATH (lacuna do ambiente; o diff não toca workflow nem segredo).
