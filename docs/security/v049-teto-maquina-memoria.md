---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teto-maquina-memoria
commit: 5e29e9360bcdb2f9c749a9ec2cb1c5c46e6dc7f0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1183, PR 1363, volta 1, cartão TETO-MAQUINA-PELA-MEMORIA)

Volta por delta: `forge-check parecer delta` deste parecer, intervalo `b86f2b33..5e29e936`; no domínio, só `hooks/agentes.py` (`teto_configurado`); fora, o teste e os dois arquivos de mutantes, lidos para conferir a cobertura do A1. A rodada anterior fica no git (commit `36db5fd1`). Classe C.

Gatilhos: controle do Forge (`hooks/agentes.py`, trava R-TETO), afrouxa regra (R-TETO, decisão do dono de 09/12 08:08, 1a).

## Achados
- A2 (recomendado) hooks/agentes.py:305 · teto_configurado valida o config do outro projeto com ler_regular e o relê em seguida por ritmo_do_projeto (:267, read_text): troca entre as duas aberturas por FIFO trava o hook sob o flock global (S5). Tire o ritmo do dict já lido.

## Sondas
- S1 · teto_configurado(pasta) com <pasta>/.forge/config.json FIFO, alarme de 3 s · espera: None na hora · obtido: None
- S2 · teto_configurado(pasta) com config.json simbólico para {"teto_agentes": 6} fora da pasta · espera: None · obtido: None
- S3 · teto_configurado(pasta) com config.json de 100000 e de 60000 colchetes abertos · espera: None · obtido: None nos dois
- S4 · teto_configurado(pasta) com {"teto_agentes": 6, "x": 70000 bytes} · espera: None · obtido: None; o legítimo {"teto_agentes": 6} dá 6
- S5 · teto_configurado(pasta) com {"teto_agentes": 6} regular e _maquina.ler_regular embrulhado para trocar o arquivo por FIFO depois de lê-lo, alarme de 3 s · espera: 6 ou None na hora · obtido: bloqueou até o alarme
- S6 · como S5, trocando o arquivo por simbólico para {"ritmo": "economico"} fora da pasta · espera: 6 (o config validado) · obtido: 1 (o ritmo veio do arquivo não validado)

## Estado dos achados anteriores
- A1 (bloqueante): **corrigido**. `hooks/agentes.py:304` lê por `_maquina.ler_regular(..., _maquina.TETO_DE_BYTES)` (`O_NOFOLLOW|O_NONBLOCK`, só arquivo regular, teto de bytes) e `:306` captura `RecursionError`. S1 a S4 dão None na hora, sem exceção. A classe `LeituraDoOutroProjeto` do teste cobre os quatro casos (FIFO com alarme, simbólico, fundo abaixo do teto de bytes, acima do teto com o mesmo config pequeno valendo 6); rodei `tests.test_teto_maquina_memoria`: 13 testes, OK.

## Detalhe dos achados
**A2, baixa.** Evidência: `hooks/agentes.py:305` chama `ritmo_do_projeto(pasta)` dentro do `try` de `teto_configurado`, depois da leitura segura de `:304`; `ritmo_do_projeto` (`:267`, leitura em `:270`) reabre o mesmo `<pasta>/.forge/config.json` com `read_text`, que segue simbólico, espera FIFO e lê sem limite. A garantia da docstring (`:302`, "só arquivo regular, sem link nem FIFO, até TETO_DE_BYTES") vale só para a primeira abertura. Caminho de ataque: o arquivo estático hostil (simbólico versionado, FIFO, gigante, fundo) já é barrado pela primeira leitura, que sai pelo `except` antes de chegar ao `ritmo`; resta a troca do arquivo na janela entre as duas aberturas, que pede um processo do mesmo usuário correndo contra o hook (ou um checkout do outro projeto coincidindo com o disparo). Com FIFO na janela (S5), o hook `agentes` para até o `timeout` de 10 s segurando a trava global e as sessões dos outros projetos esperam; com simbólico para `/dev/zero`, a leitura consome memória. A `RecursionError` da segunda leitura já é capturada (o `except` de `:306` envolve a chamada). O `ritmo` só limita para baixo (S6), então não há escalada do total, só disponibilidade e inconsistência entre as duas leituras. Por isso baixa e recomendado, não bloqueante; não marco `não explorável:` porque a janela existe e a sonda a atinge. Correção mínima: em `teto_configurado`, `ritmo = ritmo_valido(config.get("ritmo")) if isinstance(config, dict) else None` e `calcular_teto(config, ritmo=ritmo or RITMO_PADRAO)`, sem segunda abertura (a ideia TETO-RITMO-LEITURA-DUPLA); um teste que embrulhe `_maquina.ler_regular` como em S5 prova. Os outros chamadores de `ritmo_do_projeto` (`hooks/agentes.py:1617`, `hooks/vigia.py:732`) leem o config da própria raiz, guardado pela conformidade; endurecê-lo com `ler_regular` é opcional. Esforço: P. Dono: `tech-lead` (autor do PR).

## Verificações
- ci: 5e29e9360bcdb2f9c749a9ec2cb1c5c46e6dc7f0 verde. Em `gh pr checks 1363`, as 10 partes da suíte, as baterias, os passos, a instalação, a catraca e a conferência, o teto de pulados e a árvore provada em pass; só `bateria (espera parecer)` pendente, à espera dos pareceres.
- Trava de memória e carga alta: o delta não toca `lancar` nem `recusar_pela_maquina`; a recusa por `carga_alta`/`piso_memoria_gb` e o total de antes sem medida de memória seguem como no parecer anterior.
- Sondas com script em `$TMPDIR`, importando `hooks/agentes.py` do head, sem tocar o registro real da máquina.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do delta, o teste do head e seis sondas locais; nenhuma varredura de dependência, segredo ou workflow se aplica ao delta.
