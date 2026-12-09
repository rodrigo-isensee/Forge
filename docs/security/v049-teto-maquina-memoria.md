---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teto-maquina-memoria
commit: b86f2b33ae8d819044fbc49ded706ccbd3e1af31
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (E1.1172, PR 1363, cartão TETO-MAQUINA-PELA-MEMORIA)

Escopo: o diff `572c8ee3..b86f2b33` (`hooks/agentes.py`, `bin/forge-testes`, `tests/test_teto_maquina_memoria.py`, `tests/mutantes/v049-teto-maquina-memoria.json`, `changelog.d/v049-teto-maquina-memoria.md`), lido numa cópia própria. Classe C (hook de controle).

## Gatilhos
Gatilhos: controle do Forge (`hooks/agentes.py`, trava R-TETO), afrouxa regra (R-TETO, decisão do dono de 09/12 08:08, 1a).

## Achados
- A1 (bloqueante) hooks/agentes.py:303 · teto_configurado lê o config de OUTRO projeto ativo com read_text sob a trava global da máquina (:383): segue link, espera FIFO, sem teto de bytes; JSON profundo levanta RecursionError fora do except (:305) e recusa o disparo. Use _maquina.ler_regular e capture RecursionError.

## Sondas
- S1 · teto_configurado(pasta) com <pasta>/.forge/config.json FIFO, alarme de 3 s · espera: None na hora (como _maquina.ler_regular, que recusa o FIFO com OSError) · obtido: bloqueou até o alarme (KeyboardInterrupt)
- S2 · teto_configurado(pasta) com <pasta>/.forge/config.json link simbólico para um JSON {"teto_agentes": 6} fora da pasta · espera: None (link recusado, como em _maquina.ler_regular) · obtido: 6
- S3 · teto_configurado(pasta) com config.json de 100000 colchetes abertos · espera: None (config ilegível vale o total de antes, docstring :299 e corpo do PR) · obtido: RecursionError propagada

## Detalhe dos achados
**A1, média.** Evidência: `hooks/agentes.py:303` (leitura), `:305` (exceções capturadas), `:386` (chamada dentro de `with _maquina.trava()`, `:383`), `:1567` (ativação com memória medida). O hook passa a abrir o `.forge/config.json` da cópia principal de cada outro projeto ativo, pasta que vem do registro da máquina. Esse arquivo não é guardado pela sessão que o lê: a conformidade guarda só o da raiz da própria sessão (`hooks/conformidade.py:4774`), e um repositório pode versionar `.forge/config.json` como link simbólico (para `/dev/zero`, por exemplo). Caminho de ataque: conteúdo de um projeto ativo na máquina (link versionado, troca por checkout ou por processo do mesmo usuário) faz o hook `agentes` de **todos** os projetos ler esse arquivo segurando o `flock` global. Com FIFO, o hook para até o `timeout` de 10 s (`hooks/hooks.json`) e os hooks das outras sessões esperam a trava; com `/dev/zero`, a leitura sem limite consome a memória que a trava R-TETO protege; nos dois casos o hook não chega à própria decisão (nem recusa nem reserva gravada). Com JSON profundo (S3), a `RecursionError` sobe até o `except Exception` de `recusar_pela_maquina` e recusa todo disparo do outro projeto (negação cruzada, falha fechada), contra o que a docstring e o corpo do PR prometem ("nunca derruba o disparo"). Antes deste PR, cada hook lia só o próprio config, guardado. O registro da máquina já tem a defesa certa: `_maquina.ler_regular` (`O_NOFOLLOW|O_NONBLOCK`, só arquivo regular, `TETO_DE_BYTES`) e `_maquina.ler` captura `RecursionError`. Correção mínima: em `teto_configurado`, `json.loads(_maquina.ler_regular(Path(pasta) / ".forge" / "config.json", _maquina.TETO_DE_BYTES))` e `RecursionError` na tupla do `except`, com um teste por caso (FIFO, link, profundo, acima do teto de bytes) dando None e o total de antes. Esforço: P. Dono: `tech-lead` (autor do PR).

## Leitura do resto
- **Trava de memória e carga alta recusam igual.** O diff não toca `lancar` (`hooks/agentes.py:1586` em diante): `carga_alta` com `piso_memoria_gb` (`:1603`) recusa antes do teto do projeto e de `recusar_pela_maquina`, para qualquer total; o escape `FORGE_CARGA_LIVRE` segue preso a um projeto ativo (MP5). Provado pelos ataques 2 e 3 do teste (`test_2`, `test_3`), que rodei. A decisão cita "piso e folga": a folga de 4 GB existe só na admissão de tarefa pesada (`hooks/pesado.py:175`), não no hook de agentes antes nem depois; "recusa igual a hoje" se cumpre.
- **Sem medida de memória, nada afrouxa.** `teto_de` é None quando `memoria is None` (`:1567`), e o total fica o `teto_adaptativo` de antes (`test_5`).
- **O afrouxamento é o decidido e tem teto.** O total vira a soma só quando todos os ativos têm `teto_agentes` inteiro positivo; booleano, negativo, texto e `teto_maximo` não numérico dão None (total de antes). Cada projeto segue limitado pelo próprio teto (`:1617`), lido da raiz guardada pela `pasta_da_config` (A1 da v0478), a mesma usada para o próprio termo da soma (`:386`). Um config alheio inflado só aumenta a parte que cada projeto pode usar até o próprio teto, que só o usuário muda. Inteiro enorme estoura em `float` e cai no `except Exception` (recusa, falha fechada).
- **`bin/forge-testes`:** só acrescenta o teste novo ao mapa; roda mais, não menos.

## Verificações
- ci: b86f2b33ae8d819044fbc49ded706ccbd3e1af31 verde. Em `gh pr checks 1363`, as 10 partes da suíte, as baterias, os passos, a instalação, a catraca e o teto de pulados em pass; só `bateria (espera parecer)` pendente, à espera dos pareceres.
- `tests.test_teto_maquina_memoria` rodado na cópia: 9 testes, OK. Os mutantes são do review; não os refiz.
- Sondas S1 a S3 com scripts em `$TMPDIR`, importando `hooks/agentes.py` do head, sem tocar o registro real da máquina.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática com leitura do código, o teste novo e três sondas locais. Nenhuma varredura de dependência, segredo ou workflow se aplica ao delta.
