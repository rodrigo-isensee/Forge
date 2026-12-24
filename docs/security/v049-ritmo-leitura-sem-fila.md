---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-leitura-sem-fila
commit: 6dab42094c2aa4ebe1012d2cd739790341be6720
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049, ritmo do config já lido (PR 1713, E1.3794)

Aprovado, sem achado neste documento. O parecer cobre a leitura do `ritmo`, que é o que o PR muda.

## Gatilhos
Gatilhos: controles do Forge (`hooks/_comum.py`, protegido, `hooks/agentes.py` e `hooks/vigia.py`)

## Afrouxamento
afrouxamento real: não

- **Arquivo protegido:** `hooks/_comum.py:2742` só acrescenta a chave `ritmo` ao config lido. As outras chaves e a recusa do config que não é objeto não mudam. Quem usa a chave é o `ritmo_do_projeto` (`hooks/agentes.py:279-283`), que valida o valor.
- **Teste renomeado:** os casos ilegíveis que saíram de `test_ausente_invalido_ou_ilegivel_vale_o_padrao` e de `test_config_que_nao_se_le_vale_equilibrado` (lista, texto, conteúdo cortado, pasta e bytes inválidos) estão em `test_config_que_nao_se_le_recusa_e_diz_a_causa`. Ele roda o hook inteiro e exige a recusa, o que é mais forte do que a asserção anterior.
- **`test_projeto_existente_sem_o_campo_vale_equilibrado_e_o_teto_de_antes`:** conferido; espera os mesmos valores, `equilibrado` e 3.

## O que foi conferido
- **G1 da leitura prévia: fechado.** O `econômico` escrito num config regular, grande ou em link segue em 1 agente (`test_economico_em_link_ou_grande_mantem_o_limite_de_um_agente`).
- **Ritmo mais frouxo que o pedido: nenhum caminho achado.** Rodei o hook inteiro na base e no head em 77 combinações (7 formas do arquivo por 11 valores do `ritmo`), com 1 agente ativo e `teto_agentes` 6: nenhuma decisão mudou. Campo ausente ou inválido vale `equilibrado`, como antes.
- **De onde sai o ritmo:** do mesmo config do teto, lido por `ler_config` (`hooks/agentes.py:269-276`). No clone do Forge, é o da raiz da sessão, e a worktree não o muda.
- **`vigia` (`hooks/vigia.py:732`):** o ritmo passa a vir do mesmo config do teto. Muda só o aviso de PR parado, que não libera disparo.
- **Primeira leitura do config:** não muda neste PR e é igual à da base. Não segura a entrega; segue em cartão próprio.

## Provas
- CI do PR 1713 no head revisado: suíte (10 partes), instalação e mutação das quatro specs verdes; pendentes só os checks que esperam parecer e rótulo.
- Rodados aqui, verdes (58 testes): `tests.test_ritmo`, `ConfigDaWorktreeNoClone`, `UmaAberturaSo` e o teste do limite do token.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática, sonda local em pasta descartável e os testes acima. O rótulo da catraca é do dono.
