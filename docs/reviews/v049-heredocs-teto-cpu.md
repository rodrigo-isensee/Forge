---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-heredocs-teto-cpu
commit: a6a1ee3f123051ff9d503326d5442ed598923cb7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (E1.3276, PR 1650, volta 1: E1.3280)

## Sondas

## Parecer
Aprovado. Revalidação só do delta `ceb333676..a6a1ee3f1`, lido em `forge-check parecer delta docs/reviews/v049-heredocs-teto-cpu.md`: `hooks/conformidade.py`, `tests/test_hook_conformidade_custo.py` e as três specs `tests/mutantes/v049-heredocs-teto-cpu*.json`. O parecer anterior (aprovado em `ceb333676`) vale para o resto, que não mudou.

A1 da 1.ª rodada (o mesmo da segurança) fechado: o filtro `alguma_regra_alcanca` (`hooks/conformidade.py:2303-2304`) agora mantém a regra `so_forge` de `~/` fora do Forge, como o laço de `caminho_barrado`, que confere o ramo `~/` antes do `continue` do `so_forge`. A regra mantida vai só para as âncoras do home (a tupla do meio), não entra nas âncoras do projeto nem nos trechos, então o filtro fica igual ao laço sem afrouxar nada. Docstring e comentário dizem a exceção.

Teste novo `FiltroDasRegras.test_so_forge_do_home_vale_fora_do_forge_como_no_laco`: injeta uma regra `~/` `so_forge` numa cópia da política, sem manifesto do Forge, e compara o veredito com o filtro e com ele forçado a True, com o controle de que o laço barra. Comportamento, não leitura da fonte. `Base.guarda(pol=)` é só o auxiliar para isso.

Mutantes: a guarda mudada (`hooks/conformidade.py:2304`) tem um por operando: o do `so_forge` negado e o do `regras_do_forge` nas specs `v049-heredocs-teto-cpu.json` e `-2.json`, realinhados ao texto novo, e o novo do `~/` em `-3.json`. `bin/forge-mutante --cobertura --base ceb333676` diz "coberta" na linha 2304, e `--conferir` diz que o trecho de cada spec está no lugar. Rodei os três mutantes da linha 2304 (1 processo): os três morreram. O módulo `tests.test_hook_conformidade_custo` roda 6 testes, todos OK.

Commit: um `fix(conformidade)` em português, com a etapa citada.

- ci: a6a1ee3f123051ff9d503326d5442ed598923cb7 verde
Run CI 50960743322 do head: suíte 10/10, teto de pulados, instalação, bateria (passos, verificações longas, python 3.14) e mutação das seis specs do diff e da lista, tudo verde; fica só `bateria (pareceres)`, que espera o parecer. O head do PR já está em `91868b10e`, que só traz o parecer do QA (`docs/qa/`).
