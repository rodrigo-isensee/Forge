---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teto-maquina-memoria
commit: 769a2cb9c6a4db70304d1055c46842c8fbb50a74
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1187, PR 1363, volta 2, cartão TETO-MAQUINA-PELA-MEMORIA)

Volta por delta: `forge-check parecer delta` deste parecer, intervalo `5e29e936..769a2cb9`; no domínio, só `hooks/agentes.py` (`teto_configurado`, :299-310); fora, o teste e o arquivo de mutantes `-2`, lidos para conferir a cobertura do A2. A rodada anterior fica no git (commit `5e29e936`). Classe C.

Gatilhos: controle do Forge (`hooks/agentes.py`, trava R-TETO), afrouxa regra (R-TETO, decisão do dono de 09/12 08:08, 1a).

## Sondas
- S5 · teto_configurado(pasta) com {"teto_agentes": 6} regular e _maquina.ler_regular embrulhado para trocar o arquivo por FIFO depois de lê-lo, alarme de 3 s · espera: 6 na hora · obtido: 6
- S6 · como S5, trocando o arquivo por simbólico para {"teto_agentes": 6, "ritmo": "economico"} fora da pasta · espera: 6 (o config validado) · obtido: 6

## Estado dos achados anteriores
- A1 (bloqueante): **corrigido** na volta 1; o delta mantém a leitura única por `_maquina.ler_regular(..., TETO_DE_BYTES)` (`hooks/agentes.py:305`) e o `except` com `RecursionError` (:308).
- A2 (recomendado): **corrigido**. `hooks/agentes.py:306` tira o `ritmo` do dict já lido (`ritmo_valido(config.get("ritmo")) or RITMO_PADRAO`), sem reabrir o arquivo; `ritmo_do_projeto` sai de `teto_configurado` e fica só no chamador da própria raiz (:1619, config guardado pela conformidade). S5 e S6 dão 6 na hora. Config não dict (`[1]`) segue em None pelo `AttributeError` capturado, como antes.

## Verificações
- ci: 769a2cb9c6a4db70304d1055c46842c8fbb50a74 verde
- Em `gh pr checks 1363` (runs 48335914990 e 48335914966, headSha conferido igual ao Revisar-sha), as 10 partes da suíte, as baterias, os passos, a instalação, a catraca e a conferência, o teto de pulados e a árvore provada em pass; só `bateria (espera parecer)` pendente, à espera dos pareceres.
- Corpus de legítimos no head: `{"teto_agentes": 6}` dá 6; com `ritmo` `economico` e `ECONÔMICO`, 1; `acelerado`, 6; `ritmo` não texto, 6; sem `teto_agentes`, None. Igual ao de `ritmo_do_projeto` para o mesmo conteúdo.
- Teste do cartão: `tests.test_teto_maquina_memoria`, 15 testes, OK; a classe nova do A2 cobre a troca por FIFO (com alarme) e por simbólico depois da leitura.
- Trava de memória e carga alta: o delta não toca `lancar` nem `recusar_pela_maquina`; a recusa por `carga_alta`/`piso_memoria_gb` e o total de antes sem medida de memória seguem recusando igual.
- Sondas com script em `$TMPDIR`, importando `hooks/agentes.py` do head, sem tocar o registro real da máquina.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do delta, o teste do head e duas sondas locais com corpus de legítimos; nenhuma varredura de dependência, segredo ou workflow se aplica ao delta.
