# Fixtures libera das branches velhas: decisão por fixture (v048 E14.800)

O levantamento é do QA, em `docs/qa/fixtures-libera-velhas.md` (E14.313): as tabelas, as saídas do hook e as provas de
lá valem. A seção "Como se mantém" de lá descreve o teste antes desta decisão (a tabela `HOJE`) e fica substituída pela
daqui. A decisão vem aqui porque `docs/qa/` é pasta de parecer do QA: o hook `conformidade` recusa a escrita pelo
tech-lead.

## Decisão técnica

| Fixtures | Decisão | Por quê |
|---|---|---|
| trava-modelo, as 5 | obsoletas: apagadas | modelam a escrita no modelo (`templates/projeto/.githooks/`, `.forge/config.json`) com o alvo na raiz da sessão, que HOOK-NAO-PROTEGE-RAIZ-DO-FORGE recusa de propósito. O caso legítimo, mudar o modelo numa cópia de `wt/`, já libera na develop (sonda S1) |
| mp1311, as 4 que liberam | caso legítimo: ficam | o laço da skill esperar-estado com `XDG_CACHE_HOME` no `$TMPDIR` e o mutante com `sed -i` no código não têm fixture equivalente em `tests/hooks/`; as outras duas (heredoc com apóstrofo, commit e push na mesma chamada) ficam com elas para que a branch antiga possa ser apagada |
| mp1311, as 6 que barram | obsoletas: apagadas | `$TMPDIR`/`${` com ação crítica (4) e leitura que cita a prova da suíte (2) são travas que leem a grafia do comando; pela ordem do dono, não ganham volta (a proteção real fica no ambiente). Viram uma linha em `docs/kanban/ideias.md` da pasta de controle |

Com este PR na develop, as branches `melhoria/trava-modelo` e `melhoria/mp1311-conformidade-destino` podem ser apagadas.

- S1 · as 5 fixtures da trava-modelo com `CLAUDE_PROJECT_DIR` fora do clone (a sessão numa cópia de `wt/`) · espera:
  libera · obtido: as 5 liberam (rc 0, stderr vazio) no hook da develop `9d1f3bdd37c5`

## Como se mantém
`tests/test_fixtures_libera_velhas.py` roda as 4 legítimas e exige que liberem e que só elas fiquem na pasta. Se uma
voltar a barrar, o teste cai: o defeito é do hook, não da fixture. O mutante declarado no E14.313 saiu com as fixtures
que barram: este PR não muda guarda.
