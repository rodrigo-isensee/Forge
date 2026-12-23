---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ataques-vigia-na-develop
commit: 8accac8651484fd63cccd5c0b92d40d7666a13ec
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049, ataques ao vigia na develop (E1.3374, PR 1662)

E1.3381. O diff contra a base `11c379027921fa8bb91daaf76248e8dc2b26c26b` tem só o documento `docs/security/vigia-ataques-0312.md` e o fragmento em `changelog.d/`. Sem código, teste ou configuração: não há vermelho antes do verde nem mutação a rodar.

- ci: 8accac8651484fd63cccd5c0b92d40d7666a13ec verde
Lido nos check-runs do commit: nenhum pendente nem vermelho; os jobs de push na develop e a cobertura informativa saem pulados.

## Achados

- A1 (recomendado) tests/test_forge_vigia.py:235 · o ataque A2 do documento pede também o caso do check run com o mesmo nome; o teste varia só o contexto do status (sufixo, caixa, agregado, espaço) e não tem fixture de check run.
- A2 (recomendado) tests/test_forge_vigia.py:349 · o ataque B4 do documento pede saída não zero para resposta `[]`; o teste não tem o caso, e a sonda deu rc 0 com `fim=ok` e zero escrita (lista vazia é leitura válida). Registrar a exceção no teste.
- A3 (recomendado) tests/test_forge_vigia.py:471 · o nome cita a fixture de 300 PRs do ataque C2, mas ela monta 260 (250 de fork e 10 do time). Com 50 do time, a sonda deu `fim=erro` pelo teto de PRs do time, com 1 chamada. Ajustar o nome ou registrar o teto.

## Critério → teste → resultado
Critério da etapa: cada ataque do documento tem teste com o mesmo ID em `tests/test_forge_vigia.py`. Os testes são os métodos `test_<id>_*` do módulo. Nenhum ID falta: 20 de 20.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 | `test_a1_*` (2) | autor do comentário e do status | passou |
| A2 | `test_a2_contexto_parecido_nao_conta` | igualdade exata do contexto | passou (achado A1) |
| A3 | `test_a3_*` | arquivo da branch | passou |
| A4 | `test_a4_*` | reprovado vigente no head | passou |
| A5 | `test_a5_*` | rótulo | passou |
| A6 | `test_a6_*` | fork | passou |
| A7 | `test_a7_*` (2) | texto livre do PR | passou |
| A8 | `test_a8_*` | registro vencido ou corrompido | passou |
| B1 | `test_b1_*` | única escrita permitida | passou |
| B2 | `test_b2_*` | base homolog e main | passou |
| B3 | `test_b3_*` | mesclado, fechado, rascunho, segunda volta | passou |
| B4 | `test_b4_*` (3) | erro de leitura, sem parecer | passou (achado A2) |
| B5 | `test_b5_*` | texto livre no relatório | passou |
| B6 | `test_b6_*` (3) | argumento vindo do GitHub | passou |
| C1 | `test_c1_*` (3) | gatilhos dos workflows | passou |
| C2 | `test_c2_*` (4) | teto de chamadas | passou (achado A3) |
| C3 | `test_c3_*` (2) | prazo e processo filho | passou |
| D1 | `test_d1_*` (2) | head mudado na releitura | passou |
| D2 | `test_d2_*` | merge, troca de base, erro 422 | passou |
| D3 | `test_d3_*` | duas sessões juntas | passou |

O método `test_a2_toda_chamada_ao_gh_mira_o_repositorio_do_origin_mesmo_com_gh_repo_de_fora` leva o ID A2, mas cobre o repositório alvo, não o contexto parecido; a cobertura do A2 vem do outro método.

## Cenários e resultado real
- `python3 -m unittest discover -s tests -p test_forge_vigia.py`, no commit `cb6e0f8e75d720493f2104cf90674e841291ecc9` (o revisado mais o parecer de review): 35 testes, OK.
- Sonda fora da árvore, com as fixtures do módulo: resposta `[]` e 300 PRs com 250 de fork (resultados nos achados A2 e A3).
- Cópia do documento: sha256 `8befd0f8bb5e5ba4c914ca5b00340e248cf799b8bb12cd655d16d8ab3e7b2feb` igual ao do repositório de controle.
- `forge-check docs --base develop`: ok.
- A leitura do item C1 como registro de 03/12 está no corpo do PR: `catraca.yml` reage a `ready_for_review`, exceção conferida por `test_c1_excecao_ready_for_review_so_na_catraca_leve`.
- Acessibilidade e permissões de usuário: n/a, sem tela nem código novo.
