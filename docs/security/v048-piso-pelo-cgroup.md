---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-piso-pelo-cgroup
commit: 2d7944155e9b139602f8be6473acf426b34b2063
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048 (piso de memória e núcleos pelo cgroup), 1ª rodada

E14.1489, PR #1147 (classe C), head 2d794415 sobre a develop 800ed5e4. Diff lido inteiro: `bin/forge_apoio_testes.py`, `hooks/agentes.py`, `scripts/suite-paralela.py`, `tests/test_piso_cgroup.py`, `tests/mutantes/v048-piso-pelo-cgroup.json` e o fragmento do changelog.

Gatilhos: hook (controle do Forge: `hooks/agentes.py`, piso de memória do R-TETO).

## Leitura
- Só aperta, nunca afrouxa: `hooks/agentes.py:141-143` e `scripts/suite-paralela.py:261-263` trocam a memória e o total por `min(nó, container)`; `hooks/agentes.py:121` e `scripts/suite-paralela.py:241-244` trocam os núcleos por `min(nó, cpu.max)`. `carga_alta` (`hooks/agentes.py:156-161`) compara só a memória com o piso, sem razão sobre o total. Com o cgroup ilegível ou sem limite (`max`), os campos ficam None e vale o nó, como antes. Nenhum caminho da mudança sobe a memória vista nem os núcleos: o `FORGE_CGROUP`, que diferente de `FORGE_NPROC` e `FORGE_PROC` não é registrado como escape (`hooks/agentes.py:1484`), só pode baixar o teto, e por isso não é escape.
- Carga de código: `hooks/agentes.py:107` e `scripts/suite-paralela.py:233` executam `bin/forge_apoio_testes.py` pelo caminho da própria árvore do plugin (mesma fronteira de confiança do hook); o módulo só define constantes e funções no topo, sem efeito ao carregar.
- Leitura: só `read_text` de arquivos do cgroup, sem gravação, sem subprocesso e sem dado do arquivo em mensagem ou log.
- Teste: `python3 -m unittest tests.test_piso_cgroup` deu `Ran 9 tests ... OK`. Sonda local com `FORGE_CGROUP` simulado (1 GiB de limite, 0,5 GiB em uso, `cpu.max` 1 núcleo): `nucleos()` 1 e `medir()` com 0,5 GB livres, abaixo do piso padrão: o disparo é recusado.

## Achados
- A1 (recomendado) bin/forge_apoio_testes.py:32 · não explorável: `cpu.max` com período 0 ou valor enorme dá ZeroDivisionError/OverflowError fora do except (:33, e agentes.py:109); o hook cai e o ADR 0003 libera o disparo. Só via FORGE_CGROUP do dono; o kernel limita o período. Correção: pegar ArithmeticError.

## Sondas

## Detalhe dos achados
A1. Evidência: `bin/forge_apoio_testes.py:32` divide por `int(periodo)` e o except de `:33` só pega `ValueError` e `IndexError`; no hook, `hooks/agentes.py:109` também não pega `ArithmeticError`, e `nucleos()` (`:122`) só pega `ValueError` e `OSError`. Reproduzido: `FORGE_CGROUP=<pasta com cpu.max "1 0">` e `nucleos()` sai com `ZeroDivisionError: division by zero`; o `executar` de `hooks/_comum.py:2991` libera o disparo (ADR 0003) e registra em `erros.log`. Caminho de ataque: nenhum realista. O `FORGE_CGROUP` vem do ambiente do processo do Claude Code (o dono), que já tem `FORGE_CARGA_LIVRE`; o agente não muda o ambiente do hook, e o kernel não aceita período abaixo de 1000 µs nem limite de memória que estoure o float. Severidade: informativa. Correção mínima: `except (ValueError, IndexError, ArithmeticError)` nos dois blocos de `limites_do_cgroup` do módulo (`:28` e `:33`), o que cobre o hook e a `suite-paralela`. Esforço: P. Dono: devops-engineer (autor do PR).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a classe de teste nova, a sonda local do A1. Sem varredor de segredos nem SAST no PATH desta estação (lacuna registrada); o diff não traz credencial nem configuração. A suíte inteira roda no CI.
- ci: `gh pr checks 1147` no head 2d794415, rc=0: 21 `pass` (bateria, catraca, instalação 3.14, suíte 3.12 partes 1/10 a 10/10, teto de pulados, árvore já provada); os 5 `skipping` são os jobs de push na develop e a cobertura informativa.
