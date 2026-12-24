---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-leitura-sem-fila
commit: 6dab42094c2aa4ebe1012d2cd739790341be6720
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, ritmo do config já lido (PR 1713, E1.3793, 1.ª rodada)

- ci: 6dab42094c2aa4ebe1012d2cd739790341be6720 verde

Fora desse verde, só o que espera parecer e rótulo do dono. A mutação das quatro specs do diff passou.

## Afrouxamento
afrouxamento real: não

- **Arquivo protegido:** `hooks/_comum.py:2742` acrescenta a chave `ritmo` ao config; nenhuma outra chave nem a recusa do config que não é objeto muda.
- **Testes que saíram de `tests/test_ritmo.py`:** os casos ilegíveis (lista, texto, JSON cortado, pasta, bytes fora do UTF-8) estão em `test_config_que_nao_se_le_recusa_e_diz_a_causa`, que roda o hook inteiro e exige a recusa. É mais forte do que esperar `equilibrado` da função.
- **`test_projeto_existente_sem_o_campo_vale_equilibrado_e_o_teto_de_antes`** (a catraca pede conferência): espera os mesmos valores, `equilibrado` e 3; só a origem mudou, para o `hook.config()`.

## Leitura prévia
- **N1 fechado:** config em link ou grande sem o campo `ritmo` vale `equilibrado`, como decidiu o dono em 12/11. `test_fora_do_economico_o_teto_fica_em_link_ou_grande` confere as três formas do arquivo, com mutante declarado.
- **N2 fechado:** a recusa que cita o ritmo só sai quando o `econômico` está mesmo escrito, e aí a dica resolve. O config ilegível é recusado antes (`hooks/agentes.py:1778`), com a causa certa e sem citar o ritmo; o teste exige as duas coisas.
- **N3 fechado:** a frase saiu dos riscos do PR, que agora diz que o config ilegível já era recusado antes do teto.

## Arquivos fora do primeiro brief
Todos pertencem à entrega, e o PR justifica cada um.
- `hooks/_comum.py`: é onde o config é lido; sem a chave, o ritmo pediria outra leitura.
- `hooks/vigia.py` e `tests/test_conformidade_verde.py`: chamam `ritmo_do_projeto`, que mudou de parâmetro. No teste, nenhuma asserção muda.
- `v0457-e3.json`, `v049-teto-maquina-memoria-2.json` e `z075-uma-delegacao-por-branch.json`: os trechos citados mudaram. Na primeira, dois mutantes passam a guardar a recusa do config ilegível, porque as linhas de antes saíram.
- `tests/test_agentes_hash_brief.py`: só ganha o teste do limite do token, que conserta a mutação deste PR.

## O ritmo no `vigia`
Aceitável, e melhor que antes. No clone do Forge, o teto já vinha da raiz da sessão (`ler_config`) e o ritmo, da worktree: o aviso podia usar um limite diferente do que o hook `agentes` aplica. Agora os dois saem do mesmo config. O efeito fica no aviso de PR parado, que não libera nem recusa disparo. Fora do clone, nada muda.

## O teste do token
Mede o que o mutante troca. O mutante tira o corte de `hooks/agentes.py:1293`; o teste cita o mesmo brief num token de 4096 caracteres, que conta, e num de 4098, que não conta. Sem o corte, o segundo contaria, porque o caminho é normalizado antes de abrir. O log do CI mostra esse mutante morto, e o resultado não depende de relógio. Os testes de tempo continuam.

## O que mais foi conferido
- Tamanho (H1): 3 arquivos de código, menos de 20 linhas mudadas, um comportamento.
- `ritmo_do_projeto` só é chamado pelos dois hooks e pelos testes; não sobrou chamada com a pasta.
- Rodados aqui, verdes (67 testes): `tests.test_ritmo`, `BranchesDaReserva`, `ConfigDaWorktreeNoClone` e `UmaAberturaSo`.
- Mutação não rodada aqui: o `bin/forge-mutante` recusou pela carga da máquina. Vale a do CI.
- A `develop` atual entra sem conflito.

## Achados
- A1 (recomendado) changelog.d/v049-ritmo-leitura-sem-fila.md:2 · a frase final fala do hook inteiro, e o item trata só a leitura do `ritmo`; trocar por "a leitura do ritmo não espera mais", como o corpo do PR já delimita em "Riscos e pendências"

## Sondas

## Parecer
Aprovado no head 6dab4209. O conserto é simples, tira uma leitura em vez de acrescentar guarda e fecha os três pontos da leitura prévia. O A1 é de texto e não devolve a entrega. O rótulo da catraca é do dono.
