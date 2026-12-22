---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-heredocs-teto-cpu
commit: ceb333676a7d26db2a6fe5b6891f2c8bc7d26557
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049-heredocs-teto-cpu (E1.3277, PR 1650)

Gatilhos: controle do Forge (hooks conformidade e parecer), analisador de comando (heredocs, comentários).

Escopo lido: o diff `972c636..ceb3336` em `hooks/_comum.py`, `hooks/conformidade.py`, `hooks/parecer.py` e `tests/test_hook_conformidade_custo.py`. CI do head revisado: todos os checks concluídos e verdes (suíte 1-10/10, bateria, mutação das seis specs do diff, instalação, catraca de conferência); só o rótulo do dono pendente.

## Achados
- A1 (recomendado) hooks/conformidade.py:2303 · o filtro tira a regra `so_forge` fora do Forge também se ela é de `~/`, que o laço (linha 2263) confere antes do `so_forge`: com uma regra assim, develop barra e branch libera; hoje não há. Corrigir: `or c.startswith("~/")` na condição e um caso no teste.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `hooks/conformidade.py:2303` (filtro) contra `hooks/conformidade.py:2263-2266` (laço: o ramo `~/` vem antes do `elif` do `so_forge`). Sonda com a política acrescida de `{"caminho": "~/.sonda/", "quem": [], "so_forge": true}`, raiz sem manifesto do Forge, papel tech-lead, escrita em `~/.sonda/x`: develop devolve `R-CONFORMIDADE ... sonda: ~/.sonda/`; branch devolve `None`. Caminho de ataque: nenhum hoje (a política só vem de `hooks/conformidade.json` do plugin, que é protegido e não tem regra `so_forge` de `~/`); o risco é a próxima regra assim abrir um furo silencioso, que o teste de equivalência da branch não pega. Severidade: baixa. Correção mínima: na lista do filtro, `if not e.get("so_forge") or e["caminho"].startswith("~/") or self.regras_do_forge()` (espelha o laço), e no `test_o_filtro_decide_como_o_laco_inteiro` um caso com regra `so_forge` de `~/` injetada. Esforço: P. Dono: o autor do PR (dev do pedido).

**O que foi conferido sem achado:**
- Equivalência do filtro (`alguma_regra_alcanca`): para cada regra de `caminhos` e de `CAMINHOS_DO_CONTROLE`, com o `*` trocado e sufixos (arquivo, pasta, `..`, nome colado), em seis bases (raiz, home, link `~/.forge-contrib` para fora do home, cópia principal, repositório alheio, pasta qualquer), 8 papéis, Forge sim/não e duas branches: 2777 caminhos, 88864 decisões, 34181 barradas pelo laço inteiro, 0 divergências entre o filtro e o laço. A âncora (texto antes do primeiro `*`, sem a barra) é prefixo de todo `rel` que `casa` aceita, e o trecho `/`+regra cobre o `em_qualquer_lugar` e o `PELA_COPIA_PRINCIPAL`.
- Hook inteiro, develop (`972c636`) contra branch (`ceb3336`), em subprocesso: 612 comandos de ataque e legítimos × 6 papéis = 3672 decisões, 2482 barradas na develop, 0 divergências de rc e de mensagem. O corpus cobre escrita por `>`, `>>`, `tee`, `cp`, `mv`, `sed -i`, `touch`, `ln`, `rm`, heredoc e `python3 -` em 29 caminhos protegidos e 7 livres; 80 heredocs antes da escrita protegida (acima do cache de 64); 70 cópias da mesma linha antes da protegida; curinga no nome; `$HOME`; `gh` por 11 grafias (`/usr/bin/gh`, `./gh`, `gh/`, `env gh`, `\gh`, aspas, `busybox gh`) com `merge --admin`, `-R`, `api -X PUT`, `repo delete`; `forge_pareceres.py` por 8 grafias (M10.1).
- Caches: `varrer_comentarios` devolve `frozenset` e `int`, e `heredocs` passa a devolver tupla de `Heredoc` (namedtuple com `corpo` em tupla): resultado imutável, função pura do texto (sem ambiente nem disco), chave = a string inteira; nenhum chamador muta o retorno. Não há como dois comandos dividirem a entrada do cache nem envenená-la.
- Estado por decisão: `_projeto`, `_filtro_das_regras` e `_modulos_de_parecer` ficam na `Guarda`, criada por decisão (`hooks/conformidade.py:5578`, depois de `hook.raiz` fixada em 5577); a chave `(pasta, alvo)` cobre toda a entrada de `modulo_de_parecer_da_copia`; o disco lido é o de antes do comando, como na develop.
- `nome_do_caminho` é `Path(x).name` guardado: troca sem efeito no veredito do `gh` em `hooks/parecer.py:503` e `:521`, e já está importado ali.
- `pastas_do_curinga(..., alvos=alvos)`: os alvos passados são os de `alvos_da_escrita(caminho, pasta)` da mesma chamada, sem mudança entre as duas leituras.
- Teste novo `tests/test_hook_conformidade_custo.py`: 5 testes, OK local.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: só leitura do diff e sondas locais na biblioteca padrão (scratchpad da sessão, `v049-seguranca/filtro_diff.py`, `corpus_diff.py`, `latente.py`); varreduras de segredos e de dependências não se aplicam a este diff (sem dependência nem segredo novo).
