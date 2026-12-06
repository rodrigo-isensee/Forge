---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-limiar-decisao
commit: eaf3c3abdf4d65dcbb383b7afba38237f98e6601
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (E1.749, PR 1266, folga de 4 GB do hook pesado)

## Escopo lido
Diff `b190a739..eaf3c3ab`, fora a junção da `develop` (168dcbec): `hooks/pesado.py` (o trecho do dono aplicado pelo Controlador em 4b36ffc9, que vale como do dono pela decisão de 06/12 07:44), `tests/test_hook_pesado_limiar_decisao.py` (novo), `tests/test_pesado_livre.py`, `tests/test_agentes_medida_cgroup.py`, `tests/test_maquina.py`, `tests/test_forge_mutante_teto.py` e `changelog.d/v049-pesado-limiar-decisao.md`.

## Conferência
- Requisito: a DECISÃO DO DONO de 05/12 18:26 (opção 1c, "4 GB e a carga como hoje") pede só a folga em 4 GB. O trecho muda só `FOLGA_GB = 3.0` para `4.0` (`hooks/pesado.py:175`) e o texto da docstring de `livre` (`:180`). `CARGA_MAXIMA` e a medida pelo cgroup não mudam. Faz o que foi pedido, nem mais nem menos.
- Guardas: nenhuma linha de guarda muda. A comparação `memoria >= max(...)` (`hooks/pesado.py:189`) é a mesma e segue coberta pelo mutante M2 de `tests/mutantes/v049-o7-medida-container-3.json`, cujo `de:` ainda existe na fonte. Não precisa de spec de mutante nova.
- Consumidores da constante: `bin/forge-mutante:1346` lê `pesado.FOLGA_GB`, então o mínimo do teto passa a 4.0 sem mudar nada lá. `tests/test_forge_mutante_teto.py:142` acompanha a mudança. Não sobrou nenhuma menção a "3 GB" em agents, skills, docs/regras, hooks, bin, templates ou README.
- Testes: os ramos de espera (3,9, 3,5 e 3,0 GB) e de admissão (4,0 GB exatos), o piso do projeto acima da folga, o load do servidor ignorado no cgroup e a carga sem mudança, no /proc e no cgroup. O teste novo mede o comportamento de `livre`: o `assertEqual` na constante é só um dos sete testes.
- Os nomes `test_fronteira_da_folga_3_gb_livres_com_bytes_inteiros` e `test_fronteira_exata_3_gb_e_piso_exato_admitem` ficaram com o nome antigo porque a catraca recusa o teste renomeado (o comentário na linha explica). É aceitável: o nome desatualizado é o preço da regra de não afrouxar.
- Tamanho (H1): 2 linhas de código, as do trecho do dono.
- Commits: Conventional Commits em português, um por mudança. A `develop` entrou por dependência (teste do teto só na `develop`), como o `R-FLUXO` permite.

## Provas do review
- Teste novo e afetados no head, um por vez (`python3 -I`): `test_hook_pesado_limiar_decisao`, `test_pesado_livre`, `test_agentes_medida_cgroup`, `test_forge_mutante_teto`: todos OK.
- Mutante da regressão (`FOLGA_GB = 3.0` numa cópia em scratch): `test_hook_pesado_limiar_decisao` FAILED (failures=3) e `test_pesado_livre` FAILED (failures=1). O teste novo pega a volta para 3 GB.
- ci: eaf3c3abdf4d65dcbb383b7afba38237f98e6601 verde (run 47593062811, `completed success`; `gh pr checks 1266`: tudo `pass`, pendente só `bateria (espera parecer)`).

## Parecer
Aprovado no head eaf3c3ab. A mudança aplica a decisão 1c do dono com o menor diff possível, e os testes provam a fronteira nos dois caminhos de medida. Sem ajustes.
