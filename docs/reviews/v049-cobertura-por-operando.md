---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-cobertura-por-operando
commit: fb05c21e10df2375997a3cb21324c550771f7870
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1437, PR 1391, MUTANTE-COBERTURA-POR-OPERANDO, P1b: crédito por operando com as travas)

- ci: fb05c21e10df2375997a3cb21324c550771f7870 verde
- run do CI: 48609514893 e catraca 48609514321, todos pass no sha revisado (suíte 1/10 a 10/10, instalação, passos, verificações longas, teto de pulados, catraca e conferência); pendente só `bateria (espera parecer)`; jobs de push na develop pulados
- mutação oficial (rev fb05c21e10df): `/root/.forge-contrib/mutante-1391-a.log` OP1 a OP41 morreram (41), `/root/.forge-contrib/mutante-1391-b.log` M1, M2 e M4 a M9 da `v048-mutante-trocas-lista` morreram (8), rc=0; OP4 e OP5 por erro do teste declarado (seção própria abaixo)
- teste do item rodado aqui: `python3 -m unittest tests.test_cobertura_por_operando`, 37 testes, OK em 25,1 s; sem suíte nem mutação (o brief)

## Parecer
Aprovado no head fb05c21e. O patch faz o que o E1.1418 pede para o P1b: a condição nova de raiz `and`/`or`, sem par na base, pede um mutante com teste por folha, e o crédito só entra junto com as travas que os ataques 294 marcam como bloqueantes do P1. A editada segue pelo piso até o P2, como o desenho 54 (seção 5) manda.

Travas, conferidas no código contra os ataques 294 e o desenho 54:
- **A1 (pares juntos, duas fontes iguais):** `grupos` agrupa por `(spec, id)` em `analisar_com_textos` (bin/forge-mutante:900-902), e `mutado` aplica todos os pares sobre o mesmo texto; o `--cobertura`, que parte o mutante por par, e a catraca, que o passa cru, chegam ao mesmo grupo (AR-14). Testes: `ParEscudo.test_pares_em_dois_operandos_nao_cobrem_nenhum` e `test_cobertura_e_catraca_dao_as_mesmas_faltas`.
- **A1b (par em outra condição):** a correção pedida era "todo par dentro de C"; o código exige o texto fora de C igual (prefixo `h[:ini]`, sufixo `h[fim:]` e sem sobreposição, :864-865), o que implica a pedida e é mais simples. `test_pares_em_duas_condicoes_nao_cobrem_operando` confere a S-A1b no `--cobertura` e no `pela_catraca`, iguais. Mutantes OP29 e OP31.
- **A6 (vizinho absorvido):** `sai` só tira da comparação o filho inteiro fora das janelas do head com par no mesmo intervalo deslocado no mutado (:764-768); o resto entra pelo `dump`. A S-A6a e a variante à esquerda estão em `test_troca_do_operador_que_absorve_o_vizinho_nao_cobre`, com as 3 faltas. Mutante OP16 (pareamento por posição → toque).
- **A7 (`x or x`):** `conta_h[texto] > 1` recusa o crédito quando há outra cópia livre (:777), falha fechada como a segurança pediu; `test_duas_trocas_na_segunda_copia_nao_cobrem_a_primeira` com a S-A7. Mutante OP21.

Review do PR 1385: o A1 (retorno de `descontar_editadas` sem uso nem teste) fechou: o retorno marca `editadas` (:899) e `Preparo.test_descontar_editadas_devolve_os_pares_usados` confere o par de mais nomes, a velha num par só e a nova sem velha. O A2 (segundo `ast.walk` no teto) fechou: os nós de cada lado saem de um percurso só (`cabeca.nos` e `nos_velhos`, :889-892), usados em `condicoes(..., nos=)` e no teto; `nos_de_condicao` não desce mais na condição achada.

Tamanho: 125 adições e 24 remoções em `bin/forge-mutante` (`git diff --numstat` frente ao Base-sha), 149 linhas, abaixo das 150 (H1); um comportamento (o crédito por operando com as travas). Guardas: um mutante por linha de guarda mudada, 41 em 6 specs de até 8, todos mortos. Os `de` antigos realinhados (`guarda-sem-mutante`, `-5`, `v049-cobertura-preparo`) e a `v048-mutante-trocas-lista` com pedido próprio passaram na rodada -b. Fragmento em `changelog.d/`. Critério de reversão no PR, com a ressalva A5.2 do desenho 48.

Código: `mutado` guarda `None` no cache antes do laço, então o par ausente ou sobreposto não reanalisa; a chave do cache leva o `para` (S-A3e). Em `casa`, o veredito de fachada agora aplica a troca só na 1.ª ocorrência (antes, `replace` em todas); não muda o veredito, porque a rodada já recusa o `de` repetido. `indice` por byte inicial é único entre as condições mais externas.

## OP4 e OP5: morreram por erro, não por asserção
Os dois mutantes têm um só comportamento possível no ramo que guardam: o `TypeError`. Por isso o erro é a forma do comportamento quebrado, e não um acidente do teste. A rodada confere que o teste passa sem o mutante ("passa sem ele"), então o erro vem da troca.
- **OP4** (`bin/forge-mutante:664`, `if nos is None` → `if False`): sem `nos`, a `condicoes` itera `None`. O teste declarado (`Preparo.test_condicoes_usa_a_arvore_recebida`) chama `condicoes(texto, arvore)` e `condicoes(texto)` e afirma a lista devolvida. É o contrato dos chamadores sem `nos` (`bin/forge-mutante:1130`, `tests/test_forge_mutante.py:1627,1630,1663`). O teste prova o comportamento: nenhum valor errado poderia ser afirmado, porque o mutante não devolve valor. O outro lado da guarda (o `nos` recebido ignorado, árvore percorrida de novo) só custa tempo e é equivalente no veredito. Nada muda.
- **OP5** (`bin/forge-mutante:720`, `cache is None` → `cache is not None`): o mutante tem dois efeitos. (a) Sem `cache`, `cache` fica `None` e `mutado` quebra em `pares not in None`. O teste declarado (`Cobertura.test_troca_que_nao_muda_o_ast_e_mutante_de_fachada`, `assertRaises(ValueError)`) chama `casa` sem cache e morre porque o `TypeError` não é `ValueError`. Ele prova o contrato de `casa` sem cache. (b) Com `cache`, que é o caminho de `analisar_com_textos` e a razão do argumento (A3), `casa` passa a usar um dicionário novo a cada chamada, e o texto mutado é analisado de novo em `operandos_sem_credito`. Nenhum teste declarado vê o lado (b). Pelo raciocínio, sem rodar a mutação, `CustoECache.test_parse_do_mutado_uma_vez_por_troca_em_condicao_de_muitos_operandos` mataria o OP5 por asserção (`len(mutados) == len(set(mutados))`). O que muda: declarar esse teste também no OP5, para que o cache compartilhado (A3) tenha prova por asserção. Recomendado (A1).

## Achados
- A1 (recomendado) tests/mutantes/v049-cobertura-por-operando.json:52 · OP5 morre só pelo lado sem cache (TypeError fora do assertRaises); o lado com cache (casa com dicionário novo, o A3) não tem teste declarado; declarar também CustoECache.test_parse_do_mutado_uma_vez_por_troca_em_condicao_de_muitos_operandos, que pelo raciocínio o mata por asserção.
