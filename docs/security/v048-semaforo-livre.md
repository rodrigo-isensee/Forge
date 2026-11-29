---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-livre
commit: 654fdd784600300e7ee37f54505c6ccc4a633da9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (O7 PR1, livre() do semáforo)

1ª rodada (E14.227), head 654fdd78 sobre a base c6edfe25. Diff lido inteiro: `hooks/pesado.py` (+18), `tests/test_pesado_livre.py` (8 testes), `tests/mutantes/v048-semaforo-livre.json` (M1 a M4), fragmento do changelog.

## Gatilhos
Gatilhos: hook (controle do Forge: `hooks/pesado.py`, semáforo de tarefa pesada).

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. O que foi conferido:

- **Sem efeito na trava hoje:** `livre()` (`hooks/pesado.py:168`) não tem chamador em produção (`grep "livre("` em `hooks/`, `bin/`, `scripts/` só acha a definição e o `pesado_livre` já existente em `hooks/agentes.py:529`, que não a chama). A admissão não muda; nada a contornar.
- **Leitura de /proc injetável:** `proc` vai a `agentes.medir` (`hooks/agentes.py:108-123`), que lê só os nomes fixos `loadavg` e `meminfo` sob a raiz dada; o parâmetro só vem do chamador (hoje, os testes), e o caminho por ambiente (`FORGE_PROC`, `hooks/agentes.py:111`) já existia e é registrado como substituto da medida (`hooks/agentes.py:1307`). Não há caminho para o hook ler arquivo arbitrário escolhido por entrada de ferramenta ou de modelo, nem o conteúdo lido sai do processo: vira só número.
- **Falha fechada:** medida ausente ou inválida com vez viva não admite (`hooks/pesado.py:177-178`); sondas locais: `nan` e `inf` em `loadavg` e `loadavg` como ligação simbólica para um arquivo de texto qualquer dão `False` (espera), sem exceção. Sem vez viva admite sempre (`hooks/pesado.py:172-173`), que é o desenho declarado contra a fome, não um desvio.
- **Testes:** os 8 de `tests/test_pesado_livre.py` passam localmente (`Ran 8 tests ... OK`); os mutantes M1 a M4 cobrem os quatro limites (sem vez viva, carga no limite, piso mais folga, sem medida).

Observação de desenho, fora da segurança (para o `tech-lead` no PR2): `livre()` usa `agentes.PISO_GB_PADRAO` (`hooks/pesado.py:179`), não o piso configurável de `agentes.piso_de_memoria(config)`; com piso configurado acima de 2 GB, a folga de 4 GB passa a contar a partir do padrão. Sem impacto hoje (sem chamador).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, execução local do teste novo e sondas de borda em diretório temporário. CI do PR #993 no Revisar-sha: suíte (5 partes), bateria (passos, pareceres, verificações longas), instalação e teto de pulados verdes; só a catraca vermelha, que espera os pareceres.
