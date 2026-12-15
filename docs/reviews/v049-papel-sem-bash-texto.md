---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-papel-sem-bash-texto
commit: 8e5483a3259bb995a088268facde6ba26f4b7aad
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2409), PR 1538, corte C06: prova por arquivo para quem não tem Bash

Escopo completo do diff `92464bcc..8e5483a3` (5 arquivos): `agents/software-architect.md`, `agents/ux-designer.md`, `changelog.d/v049-papel-sem-bash-texto.md`, `tests/mutantes/v049-papel-sem-bash-texto.json`, `tests/test_papel_sem_bash_prova.py`.

## O que o brief pede conferir: nenhuma regra nem invariante saiu
- Invariantes: varri todas as strings de `tests/config.json` (de 6 caracteres ou mais) contra o texto antigo e o novo dos dois agentes; nenhuma que existia na base sumiu no head (0 perdidas).
- Literais dos testes e scripts (`tests/`, `bin/`, `scripts/`): nenhum literal relevante presente na base sumiu; as únicas coincidências são palavras soltas ("quando", "antes de", "tarefa"), que não apontam para os agentes. O teste do protótipo (TextosAQ3Ux) está atendido pelo commit 8e5483a3, que mantém a frase fixada.
- IDs de regra, ADRs e trechos em código: o conjunto de `R-*`, `ADR n`, `PAR-P2` e trechos entre crases é o mesmo na base e no head nos dois agentes, mais os três trechos da linha nova (`PQ-N (cmd)`, `forge-check proximo`, `PQ-N: arquivo (equivalente a <cmd>)`). `R-DISCOVERY`, `R-SEGURANCA`, `R-DECISAO` e `R-CONFORMIDADE` continuam citados.
- Sentido das frases reescritas, lido uma a uma: "no mínimo três alternativas" virou "três ou mais" (igual); "Não escreve código de produção. Pode escrever esqueletos" virou uma frase só com o mesmo alcance; "fazem parte do desenho, não vêm depois" virou "entram no desenho, não depois"; "antes de qualquer desenvolvimento" virou "antes do desenvolvimento". Nenhuma obrigação, proibição nem dono mudou; o `tools:` dos dois agentes não mudou (sem Bash).

## Checklist (leitura, regras do `praticas.md` que alcançam o diff)
1. Faz o pedido: a linha nova está em `## Limites` dos dois agentes, com o formato `PQ-N: arquivo (equivalente a <cmd>)`; o fragmento do changelog a registra como interino.
2. Regras com ID e ADRs: sem afrouxamento (ver acima); neutralidade sem termo de projeto.
3. Legibilidade: o teste é curto, com helpers de um propósito; o orçamento de tamanho dos agentes passa (`tests.test_orcamento_instrucao` verde local e no CI).
7. Testes: `test_cada_agente_traz_a_regra` cobre a presença da regra nos dois agentes; `test_a_regra_vale_porque_o_agente_nao_tem_bash` prende a regra à falta de Bash no `tools:`; `test_sem_um_termo_a_linha_nao_vale` prova que cada um dos cinco termos é exigido. Os dois mutantes declarados (remoção da linha em cada agente) apontam para o teste de presença; a perna `mutação (specs do diff)` do CI passou no head.
9. Commits: dois, Conventional Commits em português, com o ID da etapa.

## Ferramentas (citadas, não refeitas)
- `gh pr checks 1538`: no head 8e5483a3, tudo `pass` (suíte 10/10, instalação, mutação das specs do diff, catraca (conferência), teto de pulados, árvore já provada), fora `bateria (espera parecer)`, que espera este parecer.
- Local: `python3 -m unittest tests.test_papel_sem_bash_prova tests.test_orcamento_instrucao` com 15 testes OK. O `bin/forge-mutante` local recusou pelo semáforo (carga da máquina acima do teto); vale a perna de mutação do CI.

## Parecer
Aprovado. As frases reescritas mantêm o sentido, nenhuma invariante de `tests/config.json`, nenhum ID de regra e nenhum literal fixado por teste saiu dos dois agentes, e a regra nova da prova por arquivo está presente e coberta por teste e mutante.

- ci: 8e5483a3259bb995a088268facde6ba26f4b7aad verde
