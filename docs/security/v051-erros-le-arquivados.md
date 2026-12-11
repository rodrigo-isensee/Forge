---
tipo: revisao-seguranca
contrato: 1
pedido: v051
branch: melhoria/v051-erros-le-arquivados
commit: a9fd9420f6b3e06c5acc7cfdff77e20fd8586f65
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v051 (PR 1404, E2.5)

Gatilhos: sensível da catraca (bin/forge_erros.py, conferência da retro de erros do fechamento).

Escopo lido: o diff `34899e71..a9fd9420` (bin/forge_erros.py, tests/test_forge_erros.py, tests/mutantes/v051.json, tests/mutantes/v048-forge-erros-8.json M52, changelog.d). Os commits acima do a9fd9420 (886413f6, 30ef71d0) só trazem os pareceres de review e QA.

Veredito: aprovado. A mudança só acrescenta arquivos à leitura; nenhum caminho dela tira erro da conferência nem afrouxa a retro.

- **Teto:** `TETO` segue 1000000 (bin/forge_erros.py:20), e o arquivado passa pela mesma `ler(arq)` (bin/forge_erros.py:72): O_NOFOLLOW, O_NONBLOCK, só arquivo regular, leitura de no máximo teto+1 bytes. Arquivado de 2 MB, FIFO e ligação simbólica no último componente viram motivo `ilegível` (sonda local abaixo), e motivo reprova a conferência (falta_na_retro e linha_do_pr_main, bin/forge_erros.py:121-136 e 163). Teste: `PedidosArquivados.test_arquivado_acima_do_teto_vira_motivo` e `test_arquivado_no_teto_ainda_e_lido`.
- **Nome com controle:** o motivo usa `FORA_DO_NOME` no nome (bin/forge_erros.py:69) e a chave sanitiza o `pedido` já sem o sufixo `-historico-<n>` (bin/forge_erros.py:83). Sonda local: o arquivado `v1-historico-1<ESC>[31m<LF>.md` saiu como a chave `v1-historico-1??31m?@...`, sem controle. O M52 foi reancorado em `pedido`, e o teste dele (`test_nome_do_pedido_com_controle_sai_saneado_na_chave`) mata a troca.
- **Afrouxar a retro:** o arquivado só soma erros (mais linhas a cobrir na retro). A deduplicação por chave (bin/forge_erros.py:85) só junta linhas de texto idêntico no mesmo minuto e no mesmo pedido, com a mesma classe; não some com erro distinto. Para o pedido ativo, `pedido = arq.stem` é o valor de antes: nada muda na chave dele. Arquivado forjado com chave de outro pedido só cria exigência a mais (fail-closed). Esconder erro apagando ou renomeando o arquivado (prefixo `_`, subpasta) é o mesmo poder de quem já edita o `## Histórico` ativo: não é caminho novo.
- **Mutantes:** `forge-mutante tests/mutantes/v051.json` no 886413f6 (mesma árvore de código do a9fd9420): M1, M2 e M3 morreram. O M52 foi recusado por carga (`load1/nproc 1.00 no teto 0.75`); apliquei-o à mão numa cópia em $TMPDIR (troca única de `chave = f"{FORA_DO_NOME.sub("?", pedido)}@` por `chave = f"{pedido}@`) e o teste dele falhou (`FAILED (failures=1)`): morto.
- **Suíte:** o CI do 886413f6 concluiu verde em todos os jobs (suíte 1-10/10, bateria, instalação, pareceres); a árvore de código é a do a9fd9420. Rodei localmente só `tests.test_forge_erros` (59 testes, OK).

## Achados
- A1 (recomendado) bin/forge_erros.py:68 · não explorável: o glob segue a pasta `docs/pedidos/arquivo` quando ela é ligação simbólica (O_NOFOLLOW só vale no último componente); lê .md de fora do repositório, mas só soma chaves (data e sha8), igual a `docs/pedidos` antes do PR.

## Sondas

## Detalhe dos achados
A1. Evidência: bin/forge_erros.py:68 (`pasta.glob("arquivo/*.md")`) com bin/forge_erros.py:46 (O_NOFOLLOW só no arquivo). Sonda local: trocar `arquivo` por ligação simbólica para uma pasta fora da raiz fez a função ler `seg.md` de lá e devolver a chave `seg@2026-11-10 11:00#d0e52ae2`, sem motivo. Caminho de ataque: quem commita a ligação já tem escrita no repositório; o ganho é nulo (a leitura só acrescenta exigências à retro, e o que sai é nome, data e hash curto de linhas na forma estrita de erro). O mesmo vale desde antes para `docs/pedidos`. Severidade: informativa. Correção mínima, se o dono quiser fechar a classe: recusar com motivo quando `docs/pedidos` ou `docs/pedidos/arquivo` for ligação simbólica (`Path.is_symlink()`). Esforço P. Dono: o autor do E2.1 (forge:developer). Não bloqueia (`R-SEGURANCA`, não explorável).

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas ausentes no ambiente (lacuna, não instaladas): o varredor de segredos, o SAST e o auditor de dependências da skill; a mudança não toca segredo nem dependência.
