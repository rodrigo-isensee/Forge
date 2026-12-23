---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-arquivo-vira-parte
commit: dbceb67fadcc597b6b4f398f4d4bfd9c2df4ba16
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1675, arquivo de etapas vira a parte)

Etapa E1.3440. Lido: `d38eb9b4..dbceb67f`, em `bin/forge-check`, nos testes e nas duas specs de mutação.

**Afrouxamento real: não.** Nenhum bloqueio, regra ou teste foi removido. A única recusa que muda é a falha de gravação: antes era erro interno, agora é aviso em stderr com o pedido intacto, e não havia guarda apoiada nela.

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py`).

## Achados
- A1 (recomendado) bin/forge-check:9987 · não explorável: entre a conferência e o uso o arquivo é reaberto pelo nome. Trocado por FIFO nessa janela, a leitura trava com a trava da pasta presa (reproduzido); parte criada antes da linha 9997 é sobrescrita (reproduzido). Ler pelo descritor já conferido e criar a parte sem sobrescrever.

## Sondas

## Ataques do brief
Sondas locais, em repositório descartável. As trocas foram simuladas dentro da janela; não disputei a janela com um processo real.

| Ataque | Resultado |
|---|---|
| Link, FIFO ou pasta-link já no lugar do arquivo | recusado, pedido igual (`test_virada_recusa_link_e_fifo`) |
| FIFO, pasta e link nos nomes das partes 1, 2 e 3 | pulados; a virada usa a parte 4, sem perda |
| Arquivo trocado por link na janela, abaixo do limite | nada arquivado, alvo do link intacto, pedido igual |
| Arquivo trocado por link na janela, acima do limite | o link é que vira a parte; alvo intacto, E1.1 gravada no arquivo novo |
| Arquivo trocado por FIFO na janela | trava (A1); interrompida em 5 s, pedido igual |
| Pasta trocada por link na janela | o arquivo de fora é renomeado lá mesmo; nada arquivado, pedido igual |
| Parte criada por fora entre a conferência do nome e a renomeação | sobrescrita (A1) |
| 6 processos arquivando ao mesmo tempo | um arquiva, cinco não; nenhuma linha perdida, E1.1 uma vez no arquivo |
| Arquivo cortado no meio de uma letra, sob outro título | a quebra e `## Etapas` entram antes do lote; a linha nova fica inteira |
| Falha ao renomear, abrir, gravar ou no `fsync` | pedido igual; pode repetir linha, não perde (`test_falha_na_virada_deixa_o_pedido_igual`) |

## Detalhe dos achados
**A1, severidade baixa, esforço P, dono: `tech-lead` (autor).** Caminho: um processo com escrita em `docs/pedidos/arquivo/` precisa acertar o intervalo entre `abrir_o_arquivo` e `virar_a_parte`, ou entre a conferência do nome da parte e a renomeação. Quem tem essa escrita já pode apagar os mesmos arquivos, então não ganha nada novo. Os escritores da ferramenta seguram a trava de `docs/pedidos/` e não entram na janela. Por isso não bloqueia.

Correção mínima: abrir para leitura sem seguir link e sem bloquear, conferir que é regular e ler desse descritor (o `ler_bytes` de `bin/forge_erros.py` já faz isso); e trocar a renomeação por ligação do nome novo, que falha se ele existir, seguida da remoção do nome antigo.

## Provas
- CI do PR no head: suíte em 10 partes, mutação das duas specs, instalação e verificações longas verdes. Pendentes só os dois checks que esperam parecer e rótulo.
- Local: `ArquivaSozinho`, 30 testes, OK. Suíte e mutação não rodaram aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão por leitura e sondas locais; nenhuma varredura automática foi rodada, porque o diff não traz dependência, segredo nem workflow.
